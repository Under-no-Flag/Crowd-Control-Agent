"""Unified adapter for the Bund physical-visit library."""
from dataclasses import asdict, dataclass
from pathlib import Path
import sqlite3

from crowd_control_agent.contracts import BranchResult, ControlSpec, SceneSpec
from crowd_control_agent.provenance import digest, freeze, read, sha
from .bund_visits import CONTROLS, SENSORS, WORLDS, visits
from .massmotion import CONSOLE, run_native_job
from .runner import verify_history


def load_bund(workspace, scene, options, design_seeds):
    if options:
        raise ValueError("Unregistered Bund scene options")
    cfg = read(workspace / "config/experiments/bund_waterfront.json")
    if not 0 < cfg["issue_s"] < cfg["issue_s"]+cfg["control_s"] <= cfg["arrivals_until_s"] < cfg["end_s"]:
        raise ValueError("Invalid visit or intervention clocks")
    for lo, hi in cfg["view_durations_s"].values():
        if not 0 < lo <= hi:
            raise ValueError("Invalid duration support")
    if (cfg["view_durations_s"]["long"][1] < cfg["view_durations_s"]["ordinary"][1]
            or not 0 < cfg["meter_open_s"] < cfg["meter_cycle_s"]):
        raise ValueError("Incompatible residual support or metering cycle")
    operations = ("常规双向通行", f'每 {cfg["meter_cycle_s"]} 秒双向开放 {cfg["meter_open_s"]} 秒',
                  "进口只允许上行", "进口只允许下行", "关闭上下两个入口")
    controls = tuple(ControlSpec(k, ("BC_Ramp07_1", "BC_Ramp07_3"),
                                 f'{s}，从第 {cfg["issue_s"]} 秒起持续 {cfg["control_s"]} 秒')
                     for k, s in zip(CONTROLS, operations))
    return (SceneSpec(scene, (*SENSORS, "other_waterfront"), WORLDS, controls, "two_way", cfg["issue_s"],
                      cfg["end_s"], cfg["sustained_s"], cfg["service_reference_people_per_m2"]), cfg)


@dataclass(frozen=True)
class BundResult(BranchResult):
    blocked_person_s: int
    viewing_person_s: int
    travel_person_s: int
    incomplete_at_check: int
    peak_cell_people: int


def archive_states(directory):
    """MassMotion's embedded SQLite lacks RTree, so export native states with system SQLite."""
    db = directory/"waterfront.mmdb"
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True) as con:
        if con.execute("pragma quick_check").fetchone() != ("ok",):
            raise ValueError("Damaged native database")
        def states(table, column):
            return list(con.execute(
                f"select cast(AgentID as integer),cast(FirstFrame as integer),coalesce(ObjectName,'') "
                f"from {table} left join ObjectDB on {column}=ObjectID order by FirstFrame,AgentID"))
        return {"floors":states("CurrentFloorStatesRTree","CurrentFloor"),
                "targets":states("TargetActorStatesRTree","TargetActorID"),
                "gates":{end:list(con.execute(
                    f"select ObjectName,cast(FirstFrame as integer),cast(LastFrame as integer),cast(GateState as integer) "
                    f"from {end}GateStatesRTree join ObjectDB using(ObjectID) where ObjectName in "
                    "('BC_Ramp07_1','BC_Ramp07_3') order by ObjectName, FirstFrame")) for end in ("Box","Ball")},
                "population":{str(k):v for k,v in con.execute("select FrameNumber,PopulationCount from Population")},
                "identities":[r[0] for r in con.execute("select AgentID from AgentInfo order by AgentID")]}


class BundRunner:
    products = {"run": ("events.csv", "crossings.csv", "waterfront.mmdb", "playback.mm"),
                "audit": ("archive_counts.csv", "visits.csv", "routes.csv")}

    def __init__(self, experiment):
        self.cfg = experiment.native_config
        self.root = experiment.workspace
        self.worker = self.root / "src/crowd_control_agent/simulation/bund_native.py"

    def identity(self):
        return {"engine": "MassMotionConsole", "engine_sha256": sha(CONSOLE),
                "model_sha256": sha(self.root / self.cfg["model"]), "layout_sha256": sha(self.root / self.cfg["layout"])}

    def job(self, mode, b, directory):
        job = dict(mode=mode, src=str(self.root / "src"), model=str(self.root/self.cfg["model"]),
                   layout=str(self.root/self.cfg["layout"]), config=self.cfg,
                   world=b.scenario, control=b.control, seed=b.seed)
        if mode == "audit":
            job["run_files_sha256"] = sha(directory/"run_files.json")
            job["archive_states_sha256"] = sha(directory/"archive_states.json")
        return job

    def run(self, branch, initial, directory, charge):
        for mode, products in self.products.items():
            if mode == "audit":
                freeze(directory/"archive_states.json", archive_states(directory))
            run_native_job(directory, self.job(mode, branch, directory), products, self.worker,
                           "BUND_WATERFRONT_JOB", charge if mode == "run" else None)
        return self.verify(branch, initial, directory)

    def verify(self, branch, initial, directory):
        for mode, products in self.products.items():
            files = read(directory/(mode+"_files.json"))
            if (read(directory/(mode+"_job.json")) != self.job(mode, branch, directory)
                    or set(files) != {*products, mode+"_receipt.json"}
                    or any(sha(directory/k) != h for k, h in files.items())):
                raise ValueError("Changed Bund archive in " + str(directory))
        result = read(directory/"audit_receipt.json")
        if not result["success"] or result["different"] or result["service"].get("closed_entries", 0):
            raise ValueError("Unverified physical branch")
        verify_history(directory/"archive_counts.csv", initial, self.cfg["issue_s"])
        service, streak = result["service"], result["longest"]
        return BundResult(branch, result["exits"], streak.get("upper", 0), streak.get("lower", 0),
                          streak.get("other", 0), digest([branch.scenario, visits(self.cfg, branch.scenario, branch.seed)]),
                          digest([asdict(initial.observation_history), result["history_sha256"]]),
                          read(directory/"run_files.json")["waterfront.mmdb"], service["blocked"],
                          service["viewing"], service["other_travel"] + service["blocked"],
                          result["births"] - result["exits"], result["peak_cell"])
