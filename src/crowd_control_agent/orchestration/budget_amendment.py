"""Read the frozen publication bank and bind each whole history to its enrolled archive."""
import os
from pathlib import Path

from crowd_control_agent.experiments.serial_benchmark import frozen_source
from crowd_control_agent.provenance import digest, freeze, read, sha


def resolve_preset(root, cfg):
    if "inherits" not in cfg:
        return cfg
    if set(cfg) != {"id", "benchmark", "inherits", "native_threads", "thread_amendment"}:
        raise ValueError("The execution amendment can change only the archive and native threads")
    original = read(root/cfg["inherits"])
    if original["benchmark"] != cfg["benchmark"] or original["id"] == cfg["id"]:
        raise ValueError("The amended participant archive must have its own identity")
    return {**original, **cfg}


class ThreadAmendment:
    def __init__(self, root, bank, store, cfg):
        self.spec = cfg["thread_amendment"]
        portable = read(root/self.spec["parent_registration"])
        self.parent = Path(os.environ.get("CROWD_BUDGET_PARENT_STORAGE", store.parent/portable["id"])).resolve()
        if store == self.parent or store.is_relative_to(self.parent) or self.parent.is_relative_to(store):
            raise ValueError("The new archive must be separate from the original participant data")
        design = self.parent/"design/registration.json"
        methods = self.parent/"design/methods.json"
        rules = self.parent/"evaluation_design/v2/registration.json"
        if (sha(design) != portable["public_design"] or sha(methods) != portable["method_design"]
                or sha(rules) != self.spec["parent_rules"]):
            raise ValueError("The parent participant enrollment changed")
        self.design = read(design)
        if (self.design["config"] != read(root/cfg["inherits"]) or self.design["releases"] != portable["release"]
                or self.design["roster"] != portable["roster"] or self.design["native_threads"] != 16):
            raise ValueError("The original protocol, release, roster or native execution setting changed")
        self.restarted = {(split, site, h) for split, sites in self.spec["rerun"].items()
                          for site, histories in sites.items() for h in histories}
        enrolled = {(split, site, h) for split, sites in self.design["roster"].items()
                    for site, histories in sites.items() for h in histories}
        if not self.restarted or not self.restarted < enrolled or cfg["workers"] != 1:
            raise ValueError("The thread amendment must identify complete enrolled histories")
        self.parent_binding = dict(registration=sha(design), methods=sha(methods), rules=sha(rules))
        self.load_source(bank)

    def load_source(self, bank):
        """Authenticate the original inputs without re-enrolling a changed engine in the old archive."""
        path = bank.store/"design/registration.json"
        if sha(path) != self.design["native_source"]:
            raise ValueError("The frozen publication design differs from the participant enrollment")
        published = read(path)
        serial = bank.core
        core_path = serial.store/"design/registration.json"
        if (published["source_design"] != sha(core_path) or published["design"] != bank.design
                or published["test"] != bank.test or read(core_path)["parent"] != sha(serial.source.store/"design/registration.json")
                or published["gates"] != self.design["gates"]):
            raise ValueError("The public source chain changed")
        frozen_source(serial.source)
        bank.assignment = serial.assignment = serial.source.assignment
        bank.extra_seeds = read(bank.store/"curator/scenic_assignment.json")
        for split, expected in published["tasks"].items():
            tasks = {s: [bank.task(split, s, h) for h in range(1, bank.histories(split, s)+1)] for s in bank.design["sites"]}
            if digest(tasks) != expected:
                raise ValueError("History seeds, states or replicate schedules changed")
        if any(sha(bank.store/k) != v for k, v in published["gates"].items()):
            raise ValueError("The enrolled source geometry changed")

    def bind_trials(self, campaign, jobs):
        from .budget_trials import trial_name
        retained, excluded = {}, {}
        for job in jobs:
            name = trial_name(*job)
            path = self.parent/"participants"/name
            if job[:3] in self.restarted:
                if path.exists():
                    excluded[name] = {k: sha(path/k) for k in
                        ("registration.json", "ledger.json", "decision.json", "method.seal") if (path/k).is_file()}
            else:
                retained[name] = read(path/"method.seal")
        if digest(retained) != self.spec["retained_seals"] or digest(excluded) != self.spec["excluded_files"]:
            raise ValueError("The inherited submissions or excluded partial history differ from the amendment")
        path = campaign.store/"design/thread_cohorts.json"
        freeze(path, dict(parent=self.parent_binding, rerun=self.spec["rerun"], retained=retained, excluded=excluded))
        return sha(path)
