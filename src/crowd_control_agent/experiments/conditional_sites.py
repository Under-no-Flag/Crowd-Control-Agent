"""Frozen synthetic operating histories and counterfactual native branch execution."""
from copy import deepcopy
from itertools import product
import math
from pathlib import Path
import random
import sys

from crowd_control_agent.evaluation.capacity_strata import station_capacity
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .benchmark_sites import materialize
from .bund_controls import paired_gate_model
from .benchmark_threads import register_execution, thread_count


class ConditionalSites:
    def __init__(self, root, out):
        self.root = root.resolve()
        sys.path.insert(0,str(self.root/"scripts"))
        self.design = read(self.root/"config/experiments/protocols/trc_conditional.json")
        self.thread_policy = read(self.root/"config/experiments/protocols/trc_native_threads.json")
        self.base = read(self.root/self.design["base"])
        self.base["sites"]["gorge"]["entry_counter"] = True
        self.templates = {c["scene"]:c for c in read(self.root/self.base["base_protocol"])["tasks"]}
        self.capacity = read(self.root/"config/experiments/protocols/trc_development_strata.json")["station"]
        self.test = read(self.root/"config/experiments/heldout/trc_test.json")
        if self.test["development"] != self.design["id"]:
            raise ValueError("Independent split belongs to another design")
        self.store = (out or self.root/"artifacts/unified").resolve()/self.design["id"]

    def prepare(self):
        from crowd_control_agent.orchestration.native_identity import native_identity
        with exclusive(self.store/"design"):
            native = native_identity(self.root,{"tasks":[self.templates[n] for n in self.design["sites"]]})
            register_execution(self.root,self.store/"design/registration.json",dict(design=self.design,base=self.base,test=self.test,
                capacity=self.capacity,native=native,adapters={p:sha(Path(__file__).with_name(p))
                  for p in ("conditional_sites.py","benchmark_sites.py","bund_controls.py","bund_event_worker.py")}),self.thread_policy)
            cfg = read(self.root/self.templates["bund_waterfront"]["model"])
            for delay in (0,self.design["delay_s"]):
                for split in (False,True):
                    f = self.store/"models"/str(delay)/("split.mm" if split else "both.mm")
                    if not f.exists():
                        t = cfg["issue_s"]+delay
                        paired_gate_model(self.root/cfg["model"],f,t,t+cfg["control_s"],restrict=split)
            freeze(self.store/"design/gates.json",{p.relative_to(self.store).as_posix():sha(p)
                for p in (self.store/"models").glob("*/*.mm")})

    def histories(self,split,site):
        if split not in ("development","test") or site not in self.design["sites"]:
            raise ValueError("Unknown benchmark split or site")
        return (self.design["sites"][site]["development_histories"] if split=="development"
                else self.test["histories_per_site"])

    def task(self,split,site,h):
        total = self.histories(split,site)
        if type(h) is not int or not 1<=h<=total:
            raise ValueError("Unknown history")
        cfg = self.design["sites"][site]
        site_index = list(self.design["sites"]).index(site)
        seed = self.design["development_seed"] if split=="development" else self.test["first_history_seed"]
        order = self.design["development_order"] if split=="development" else self.test["first_order"]
        schedule = list(range(total))
        random.Random(seed+site_index).shuffle(schedule)
        rank = schedule[h-1]
        group = 3*rank//total
        axes = cfg["bands"][group]
        states = [dict(zip(axes,values)) for values in product(*axes.values())]
        history = seed+site_index*10000+h
        # The latent operating condition jointly generates pre-cutoff load and the
        # future band. No outcome or action is used to choose the band.
        overrides = dict(cfg["overrides"][group])
        if site=="gorge":
            overrides["warm_arrivals"] = 10+rank
        return dict(seed=history,order=order+site_index*100000+h*100,level=cfg["load_levels"][group],
                    states=states,overrides=overrides,group=group)

    def validate_state(self,site,state):
        prior = self.design["sites"][site]["prior"]
        if not isinstance(state,dict) or set(state)!=set(prior):
            raise ValueError("Expected a candidate with the published physical parameters")
        for key,bounds in prior.items():
            v = state[key]
            if key=="arrival":
                ok = v in bounds
            elif key in ("existing_residual_s","new_dwell_s"):
                ok = (isinstance(v,list) and len(v)==2 and all(type(x) is int for x in v)
                      and bounds[0]<=v[0]<=v[1]<=bounds[1])
            else:
                integral = key not in ("lower_share","future_arrival_multiplier")
                ok = (type(v) in ((int,) if integral else (int,float)) and math.isfinite(v)
                      and bounds[0]<=v<=bounds[1])
                if key=="post_arrivals" and state["arrival"]=="convoy":
                    ok = ok and v%48==0
            if not ok:
                raise ValueError("Outside the public model domain: "+key)

    def branch(self,split,site,h,state,action,rep=0,delay=0):
        task = self.task(split,site,h)
        self.validate_state(site,state)
        if (type(rep) is not int or not 0<=rep<self.design["replicates"] or
            type(delay) is not int or delay not in (0,self.design["delay_s"]) or
            action not in self.base["sites"][site]["controls"]):
            raise ValueError("Invalid replicate, decision time or control")
        base = self.base["sites"][site]["controls"][0]
        delay = 0 if action==base else delay
        folder = self.store/split/site/f"h{h:02d}"/digest(state)/f"r{rep}"/f"t{delay}"/action
        threads = thread_count(self.thread_policy,self.design["id"],split,site,h)
        with exclusive(folder):
            receipt = folder/"branch.json"
            if receipt.exists():
                record = read(receipt)
                if (record["result"]!=sha(folder/"result.json") or record["public"]!=sha(folder/"observations.json")
                    or record["inspection"]!=sha(folder/"inspection.json")):
                    raise ValueError("Native branch receipt changed")
                if read(folder/"run_job.json")["config"].get("simulation_threads",1)!=threads or read(
                        folder/"run_receipt.json").get("simulation_threads",1)!=threads:
                    raise ValueError(f"Archived simulation thread count differs at {folder}")
                return read(folder/"result.json"),folder
            spec = deepcopy(self.base)
            spec["sites"][site].update(first_history_seed=task["seed"]-h+1,first_order=task["order"]+rep-h+1,
                                       levels=[task["level"]])
            overrides = {**task["overrides"],"control_at_s":self.templates[site]["cut"]+delay}
            if threads != 1:
                overrides["simulation_threads"] = threads
            if site=="gorge":
                overrides["post_arrivals"] = state["post_arrivals"]
            row = materialize(self.root,self.store,spec,self.templates,(site,h-1,int(digest(state)[:12],16),action),state=state,
                overrides=overrides,folder=folder,gate_models=self.store/"models"/str(delay))
            if read(folder/"run_receipt.json").get("simulation_threads",1)!=threads:
                raise ValueError(f"Native thread setting differs at {folder}")
            if site=="station":
                freeze(folder/"capacity.json",station_capacity(folder,self.capacity))
            freeze(receipt,dict(split=split,history=h,replicate=rep,delay=delay,result=sha(folder/"result.json"),
                        public=sha(folder/"observations.json"),inspection=sha(folder/"inspection.json"),
                        database=row["database"]))
            return row,folder
