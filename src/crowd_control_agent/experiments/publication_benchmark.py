"""Combine the balanced cutoff library with causally timed controls and additional scenic histories."""
from copy import copy, deepcopy
from itertools import product
import os
from pathlib import Path
from random import SystemRandom
from shutil import copyfile

from crowd_control_agent.experiments import bund_inspection_clock
from crowd_control_agent.experiments.amended_benchmark import AmendedBenchmark
from crowd_control_agent.experiments.bund_common import frame_prefix
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.experiments.serial_benchmark import SerialBenchmark
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


class PublicationBenchmark(AmendedBenchmark):
    def __init__(self, root, out, spec):
        self.core = AmendedBenchmark(root, out, read(root / spec["core"]))
        if spec.get("serial_core"):
            self.core = SerialBenchmark(self.core,spec["serial_core"])
        self.__dict__.update(vars(self.core))
        self.spec = spec
        self.design = deepcopy(self.core.design)
        self.design.update(id=spec["id"], supplement=spec)
        self.design["sites"]["gorge"]["prior"].update(spec["gorge"].get("prior",{}))
        self.store = self.core.store.parent / spec["id"]
        self.test = read(root / spec["reference"])
        if (self.test["development"] != spec["id"] or self.test["source"] != self.core.spec["reference"]
                or self.test["replicates"] != self.core.test["replicates"]):
            raise ValueError("The supplementary split must extend the balanced core")
        self.thread_policy = deepcopy(self.core.thread_policy)
        self.thread_policy["design"] = spec["id"]

    def validate_state(self, site, state):
        super().validate_state(site,state)
        timetable=getattr(self,"coach_timetable",None)
        if site=="gorge" and timetable and state["arrival"]=="convoy":
            slots=len(timetable["convoy_starts_s_after_cutoff"])*timetable["convoy_duration_s"]
            if state["post_arrivals"]%slots:
                raise ValueError("The coach timetable requires whole visitors in each arrival slot")

    def histories(self, split, site):
        original = self.core.histories(split, site)
        if site == "gorge":
            return original + len(self.spec["gorge"][split])
        return original

    def task(self, split, site, h):
        if type(h) is not int or not 1 <= h <= self.histories(split, site):
            raise ValueError("Unknown history in the supplemented library")
        original = self.core.histories(split, site)
        if h <= original:
            return self.core.task(split, site, h)
        index = h - original - 1
        profile = self.spec["gorge"]
        entry = profile[split][index]
        seed, order = self.extra_seeds[index] if split == "test" else (entry["seed"], entry["order"])
        states = [dict(zip(profile["axes"], values, strict=True)) for values in product(*profile["axes"].values())]
        for state in states:
            self.validate_state(site, state)
        return dict(seed=seed, order=order, group="scheduled_coaches", level=profile["viewers"],
                    overrides={"warm_arrivals": entry["warm_arrivals"]}, states=states)

    def prepare(self):
        from crowd_control_agent.orchestration.conditional_benchmark import prepare
        prepare(self.core)
        self.assignment = self.core.assignment
        with exclusive(self.store / "design"):
            private = self.store / "curator/scenic_assignment.json"
            if not private.exists():
                rng = SystemRandom()
                count = len(self.spec["gorge"]["test"])
                seeds = rng.sample(range(76000000, 76100000), count)
                orders = rng.sample(range(780000, 781000), count)
                freeze(private, [[s, 100 * o] for s, o in zip(seeds, orders, strict=True)])
            self.extra_seeds = read(private)
            at_issue = self.store / "models/0"
            at_issue.mkdir(parents=True, exist_ok=True)
            for rel in read(self.core.store/"design/gates.json"):
                src, dst = self.core.store / rel, self.store / rel
                dst.parent.mkdir(parents=True,exist_ok=True)
                if not dst.exists():
                    try:
                        os.link(src, dst)
                    except OSError:
                        copyfile(src, dst)
                if sha(dst) != sha(src):
                    raise ValueError("The registered gate schedule changed")
            if timetable := self.spec["gorge"].get("timetable"):
                scenic=read(self.root/self.templates["gorge"]["model"])
                if set(timetable)!={"convoy_starts_s_after_cutoff","convoy_duration_s"}:
                    raise ValueError("Unexpected public coach timetable")
                starts=timetable["convoy_starts_s_after_cutoff"]
                width=timetable["convoy_duration_s"]
                if (type(width) is not int or width<1 or not starts or
                        any(type(t) is not int or t<0 or t+width>scenic["duration_s"]-scenic["cutoff_s"] for t in starts) or
                        any(n%(len(starts)*width) for n in self.spec["gorge"]["axes"]["post_arrivals"])):
                    raise ValueError("Published coach arrivals must fit the evaluation horizon and conserve demand")
                profile=self.spec["gorge"]
                if screen_name:=profile.get("screen"):
                    screen=read(self.root/"config/experiments/presets"/(screen_name+".json"))
                    ranking=self.store.parent/screen["id"]/"registration/development_ranking.json"
                    selected=read(ranking)["selected"]
                    if (not selected or sha(ranking)!=profile["selection_receipt"] or
                            selected["profile"]!={"starts":starts,"duration":width,"post":profile["axes"]["post_arrivals"][0]} or
                            selected["load"]["viewers"]!=profile["viewers"] or
                            selected["load"]["existing"]!=profile["axes"]["existing_residual_s"][0] or
                            screen["new_dwell_s"]!=profile["axes"]["new_dwell_s"][0]):
                        raise ValueError("The public coach condition differs from the sealed development selection")
                freeze(self.store/"design/coach_timetable.json",{**scenic,**timetable})
            gates = {p.relative_to(self.store).as_posix(): sha(p) for p in (self.store / "models").glob("*/*.mm")}
            freeze(self.store / "design/gates.json", gates)
            tasks = {split: {site: [self.task(split, site, h) for h in range(1, self.histories(split, site) + 1)]
                             for site in self.design["sites"]} for split in ("development", "test")}
            for site in self.design["sites"]:
                combined = tasks["development"][site] + tasks["test"][site]
                if (len({t["seed"] for t in combined}) != len(combined) or
                        len({t["order"] + r for t in combined for r in self.test["replicates"]}) !=
                        len(combined) * len(self.test["replicates"])):
                    raise ValueError("Histories or reference future orders overlap")
            freeze(self.store / "curator/test_schedule.json", tasks["test"])
            freeze(self.store / "design/registration.json", dict(design=self.design, test=self.test,
                source_design=sha(self.core.store / "design/registration.json"),
                gates=gates, code=sha(Path(__file__)), clock=sha(Path(bund_inspection_clock.__file__)),
                threads=self.thread_policy, tasks={s: digest(v) for s, v in tasks.items()}))
            freeze(self.store / "curator/test_commitment.json", dict(schedule=sha(self.store / "curator/test_schedule.json"),
                manifest=digest(self.test), design=sha(self.store / "design/registration.json")))

    def physical_source(self, split, site, h):
        return self.core if h <= self.core.histories(split, site) else None

    def public_context(self, split, site, h):
        if site=="gorge" and h>self.core.histories(split, site) and self.spec["gorge"].get("timetable"):
            view=copy(self)
            view.templates=deepcopy(self.templates)
            view.templates[site]["model"]=str(self.store/"design/coach_timetable.json")
            view.coach_timetable=self.spec["gorge"]["timetable"]
            return view,self.spec["gorge"]["timetable"]
        if site=="gorge" and self.spec["gorge"].get("prior"):
            view=copy(self)
            view.design=deepcopy(self.design)
            view.design["sites"][site]["prior"]=self.core.design["sites"][site]["prior"]
            return view,None
        return self,None

    def branch(self, split, site, h, state, action, rep=0, delay=0):
        usual = self.base["sites"][site]["controls"][0]
        if site == "bund_waterfront" and delay and action != usual:
            row, folder = Benchmark.branch(self, split, site, h, state, action, rep, delay)
            _, baseline = self.branch(split, site, h, state, usual, rep)
            stop = self.templates[site]["cut"] + delay
            if (frame_prefix(folder, stop) != frame_prefix(baseline, stop)
                    or read(folder / "inspection.json") != read(baseline / "inspection.json")):
                raise ValueError("The delayed waterfront intervention changed the pre-deployment population")
            return row, folder
        if self.physical_source(split, site, h):
            # The core can resolve certificates inherited through several previous editions.
            row, folder = self.core.branch(split, site, h, state, action, rep, delay)
            cell = self.store / split / site / f"h{h:02}" / digest(state) / f"r{rep}" / f"t{0 if action==usual else delay}" / action
            with exclusive(cell):
                freeze(cell / "inherited.json", dict(source=folder.relative_to(self.store.parent).as_posix(),
                    receipt=sha(folder / "branch.json"), database=row["database"]))
            return row, folder
        view,_=self.public_context(split,site,h)
        return Benchmark.branch(view,split,site,h,state,action,rep,delay)
