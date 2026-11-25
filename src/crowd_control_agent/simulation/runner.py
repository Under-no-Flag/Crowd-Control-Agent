"""A verified native branch is the unit shared by design and independent evaluation."""
import csv
from dataclasses import asdict
from typing import Callable, Protocol

from crowd_control_agent.analysis.streets import score_archive
from crowd_control_agent.contracts import Branch, BranchResult, ControlSpec, ExtendedInitialState, SceneSpec
from crowd_control_agent.provenance import digest, read, sha
from .festival_streets import sensors, validate
from .massmotion import CONSOLE
from .streets import native_sources, run_stage


def load_street(workspace, scene, options, design_seeds):
    if (not isinstance(options, dict) or set(options) != {"post_per_origin"}
            or type(options["post_per_origin"]) is not int or options["post_per_origin"] <= 0):
        raise ValueError("Invalid street attendance setting")
    native = read(workspace / "config/paper_b_festival_streets.json")
    native.update(options, seeds=list(design_seeds))
    native["screens"]["seed"] = design_seeds[0]
    validate(native)
    if scene == "quays":
        controls = (ControlSpec("usual", ("NorthDoor", "SouthDoor"), "两馆同时经骑楼进入市集"),
                    ControlSpec("stagger", ("NorthDoor", "SouthDoor"), "按登记时相轮流开馆门"),
                    ControlSpec("parallel", ("NorthDoor", "CanalDoor"), "北馆经骑楼、南馆经沿河副街"))
    else:
        controls = (ControlSpec("usual", ("ShopStreet",), "沿街取餐"),
                    ControlSpec("courtyard", ("FoodCourt",), "六个取餐点移入内院"),
                    ControlSpec("court_walk", ("FoodCourt", "GardenRamp"), "内院取餐并开放下行园路"))
    spec = SceneSpec(scene, tuple(c.name for c in sensors(scene)), tuple(native["arrivals"]), controls, "usual",
                     native["opening_s"], native["exit_check_s"], native["sustained_s"],
                     native["service_reference_people_per_m2"])
    return spec, native


class SimulationRunner(Protocol):
    def identity(self) -> dict: ...

    def run(self, branch: Branch, initial: ExtendedInitialState, directory,
            charge: Callable[[], None]) -> BranchResult: ...

    def verify(self, branch: Branch, initial: ExtendedInitialState, directory) -> BranchResult: ...


def verify_history(path, initial, cutoff):
    samples = initial.observation_history.samples
    wanted = {s.observed_at_s for s in samples} | {cutoff}
    with path.open(encoding="utf8", newline="") as stream:
        rows = {int(r["second"]): r for r in csv.DictReader(stream) if int(r["second"]) in wanted}
    for sample in samples:
        row = rows.get(sample.observed_at_s)
        if row is None or int(row[sample.sensor]) != sample.people:
            raise ValueError(f"Simulated history differs from public {sample.sensor} at {sample.observed_at_s}s")
    for band in initial.cutoff_ranges:
        if not band.minimum_people <= int(rows[cutoff][band.area]) <= band.maximum_people:
            raise ValueError(f"Simulated initial stock outside the initializer's range for {band.area}")


class StreetRunner:
    def __init__(self, experiment):
        self.workspace = experiment.workspace
        self.scene = experiment.task.scene
        self.cutoff = experiment.task.cutoff_s
        self.config = experiment.native_config
        self.model = self.workspace / "models/festival_streets" / (self.scene + ".mm")

    def identity(self):
        sources = native_sources(self.workspace)
        sources["embedded_compatibility_import"] = self.workspace / "scripts/paper_b_festival_streets.py"
        embedded_model = self.workspace / "src/crowd_control_agent/simulation/festival_streets.py"
        if sha(embedded_model) != sha(sources["paper_b_festival_streets.py"]):
            raise ValueError("The installed street model differs from the embedded SDK checkout")
        return {"engine": "MassMotionConsole", "engine_sha256": sha(CONSOLE), "model_sha256": sha(self.model),
                "sdk_sources": {name: sha(path) for name, path in sources.items()}}

    def branch_config(self, branch):
        cfg = dict(self.config, seeds=[branch.seed],
                   screens=dict(self.config["screens"], seed=branch.seed, arrival=branch.scenario))
        validate(cfg)
        return cfg

    def run(self, branch, initial, directory, charge):
        cfg = self.branch_config(branch)
        job = dict(seed=branch.seed, arrival=branch.scenario, control=branch.control)
        run_stage(self.workspace, self.model, cfg, self.scene, "run", directory, before_launch=charge, **job)
        run_stage(self.workspace, self.model, cfg, self.scene, "audit", directory,
                  run_files_sha256=sha(directory / "run_files.json"), **job)
        return self.verify(branch, initial, directory)

    def verify(self, branch, initial, directory):
        cfg = self.branch_config(branch)
        if read(directory / "audit_job.json")["run_files_sha256"] != sha(directory / "run_files.json"):
            raise ValueError("The native camera audit belongs to a different simulation")
        rows = score_archive(directory, cfg, (self.scene, branch.seed, branch.scenario, branch.control))
        if rows["new_entries_later_while_closed"]:
            raise ValueError(f"A visitor crossed a physically closed entrance in {branch}")
        verify_history(directory / "archive_counts.csv", initial, self.cutoff)
        receiving = max(value for k, value in rows.items()
                        if k in ("alternative_longest_same_cell_s", "receiving_longest_same_cell_s",
                                 "bypass_longest_same_cell_s"))
        return BranchResult(branch, rows["completed_at_service_check"], rows["core_longest_same_cell_s"],
                            rows["origin_longest_same_cell_s"], receiving, rows["demand_sha256"],
                            digest(asdict(initial.observation_history)), rows["database_sha256"])
