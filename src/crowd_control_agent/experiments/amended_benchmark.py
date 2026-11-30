"""Version tasks without redrawing the original curator assignments or losing physical archives."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import os
from shutil import copyfile

from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.benchmark_threads import thread_count
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


def replace_axis(states, key, values):
    old = sorted({row[key] for row in states})
    if len(old)!=len(values) or sorted(set(values))!=list(values):
        raise ValueError("Changed support must preserve the number of distinct levels")
    mapping = dict(zip(old, values, strict=True))
    return [{**row,key:mapping[row[key]]} for row in states]


class AmendedBenchmark(Benchmark):
    def __init__(self, root, out, spec):
        super().__init__(root,out)
        self.spec = spec
        self.parent = RevisedBenchmark(root,out,read(root/spec["parent_revision"]))
        self.design = deepcopy(self.parent.design)
        self.design.update(id=spec["id"], amendment=spec)
        self.store = self.parent.store.parent/spec["id"]
        self.test = read(root/spec["reference"])
        if (self.test["development"]!=spec["id"] or read(root/self.test["source"])!=self.parent.test or
                self.test["replicates"]!=self.parent.test["replicates"]):
            raise ValueError("Amendment does not identify the frozen parent split")
        if spec["bund_light_dwell_max_s"][0]<48:
            raise ValueError("Light dwell support must cover all ongoing ordinary visits")
        east,west = spec["station_light_west_percent"]
        if west!=sorted(100-p for p in east):
            raise ValueError("Light station flow bands must be mirrors")
        self.thread_policy = deepcopy(self.parent.thread_policy)
        self.thread_policy["design"] = self.design["id"]
        self.thread_policy["threads"] = {"development":4,"test":4}
        self.thread_policy["single_thread_histories"]["development"] = {
            s:list(range(1,self.parent.histories("development",s)+1)) for s in self.design["sites"]}
        self.gorge_extension = spec.get("gorge_extension")
        if self.gorge_extension:
            self.core = AmendedBenchmark(root,out,read(root/spec["core"]))
            self.design["sites"]["gorge"]["prior"].update(self.gorge_extension.get("prior",{}))

    def histories(self,split,site):
        n = self.parent.histories(split,site)
        if split=="development" and site=="station":
            return n+1
        if site=="gorge" and self.gorge_extension:
            return n+len(self.gorge_extension[split])
        return n

    def task(self,split,site,h):
        if type(h) is not int or not 1<=h<=self.histories(split,site):
            raise ValueError("Unknown amended history")
        n = self.parent.histories(split,site)
        if site=="gorge" and h>n:
            extra=self.gorge_extension
            seed,order,warm=extra[split][h-n-1]
            axes=extra["axes"]
            states=[dict(zip(axes,values)) for values in product(*axes.values())]
            return dict(seed=seed,order=order,group=0,level=extra["viewers"],
                        overrides=dict(warm_arrivals=warm),states=states)
        if h>n:
            # Add one development history to give the five original light stations an even allocation.
            first = next(j for j in range(1,n+1) if self.parent.task(split,site,j)["group"]==0)
            task = {**self.parent.task(split,site,first),**self.spec["station_extra_development"]}
        else:
            task = self.parent.task(split,site,h)
        if task["group"]==0 and site=="station":
            count=sum(self.parent.task(split,site,j)["group"]==0 for j in range(1,min(h,n+1)))
            task=dict(task,states=replace_axis(task["states"],"west_percent",
                      self.spec["station_light_west_percent"][count%2]))
        if task["group"]==0 and site=="bund_waterfront":
            task=dict(task,states=replace_axis(task["states"],"dwell_max_s",self.spec["bund_light_dwell_max_s"]))
        return task

    def prepare(self):
        from crowd_control_agent.orchestration.conditional_benchmark import prepare
        prepare(self.parent)
        if self.gorge_extension:
            prepare(self.core)
        self.assignment=self.parent.assignment
        with exclusive(self.store/"design"):
            for rel,expected in read(self.parent.store/"design/gates.json").items():
                dest=self.store/rel
                if not dest.exists():
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    try:
                        os.link(self.parent.store/rel,dest)
                    except OSError:
                        copyfile(self.parent.store/rel,dest)
                if sha(dest)!=expected:
                    raise ValueError(f"Changed gate model at {dest}")
            freeze(self.store/"design/gates.json",read(self.parent.store/"design/gates.json"))
            schedule={split:{site:[self.task(split,site,h) for h in range(1,self.histories(split,site)+1)]
                for site in self.design["sites"]} for split in ("development","test")}
            for site in self.design["sites"]:
                tasks=schedule["development"][site]+schedule["test"][site]
                if (len({r["seed"] for r in tasks})!=len(tasks) or
                        len({r["order"]+i for r in tasks for i in (0,1)})!=2*len(tasks)):
                    raise ValueError("Repeated history or future order within site")
            freeze(self.store/"curator/test_schedule.json",schedule["test"])
            freeze(self.store/"design/registration.json",dict(design=self.design,test=self.test,
                source_design=sha(self.parent.store/"design/registration.json"),
                source_schedule=sha(self.parent.store/"curator/test_schedule.json"),
                parent_rules=sha(self.parent.store/"evaluation_design/v2/registration.json"),
                inputs=sha(Path(__file__)),threads=self.thread_policy,
                effective_task_hashes={s:digest(t) for s,t in schedule.items()}))
            freeze(self.store/"curator/test_commitment.json",dict(
                schedule=sha(self.store/"curator/test_schedule.json"),manifest=digest(self.test),
                design=sha(self.store/"design/registration.json")))

    def physical_source(self,split,site,h):
        if self.gorge_extension and h<=self.core.histories(split,site):
            return self.core
        if h<=self.parent.histories(split,site):
            return self.parent
        return None

    def branch(self,split,site,h,state,action,rep=0,delay=0):
        self.validate_state(site,state)
        source=self.physical_source(split,site,h)
        clock=0 if action==self.base["sites"][site]["controls"][0] else delay
        cell=Path(split)/site/f"h{h:02}"/digest(state)/f"r{rep}/t{clock}"/action
        if source and any((source.store/cell/name).exists() for name in ("branch.json","inherited.json")):
            prior,now=source.task(split,site,h),self.task(split,site,h)
            if (all(prior[k]==now[k] for k in ("seed","order","level","overrides")) and
                    thread_count(source.thread_policy,source.design["id"],split,site,h)==
                    thread_count(self.thread_policy,self.design["id"],split,site,h)):
                row,folder=source.branch(split,site,h,state,action,rep,delay)
                if row["parameters"]!=state:
                    raise ValueError("Parent branch parameters differ")
                with exclusive(self.store/cell):
                    freeze(self.store/cell/"inherited.json",dict(source=folder.relative_to(self.store.parent).as_posix(),
                           receipt=sha(folder/"branch.json"),database=row["database"]))
                return row,folder
        return super().branch(split,site,h,state,action,rep,delay)
