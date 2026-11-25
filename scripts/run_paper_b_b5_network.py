"""Paired B5 network reruns on the anonymous receiver hall and the original Bund 3-D project."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import msvcrt
from pathlib import Path
import shutil
import sqlite3
import subprocess

from build_paper_b_blind_cohort import config as hall_config, HELPER, WORLDS
from paper_b_b5_adapters import bund_source, hall_source
from paper_b_pilot import CONSOLE, ROOT
from run_paper_b_bund_direction import load, run_one, sha
from run_paper_b_service_allocation import branch as hall_branch
from run_paper_b_l3_shared_service import unchanged


PRESET = ROOT / "config/paper_b_b5_network.json"
SPEC = load(PRESET)
OUT = ROOT / SPEC["output"]
RAW = Path(SPEC["native_root"]).resolve()
GATES = ROOT / "scripts/paper_b_b5_native_gates.py"


@dataclass(frozen=True)
class Experiment:
    spec: dict
    output: Path
    native: Path

    @classmethod
    def from_preset(cls, path):
        spec = load(path)
        return cls(spec, ROOT / spec["output"], Path(spec["native_root"]).resolve())


LEGACY = Experiment(SPEC, OUT, RAW)


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    unchanged(path, json.loads(json.dumps(data, allow_nan=False)))


def same_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        shutil.copyfile(source, destination)
    if sha(source) != sha(destination):
        raise ValueError("Changed simulation input: " + str(destination))


def snapshot(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(body.encode("utf8"))
    if path.read_bytes() != body.encode("utf8"):
        raise ValueError("Changed registered adapter: " + str(path))


def cells(role, experiment=LEGACY):
    for case in ("hall", "bund"):
        panel = experiment.spec[case]
        for history, order in panel[role]:
            for world in panel["worlds"]:
                for action in panel[role + "_actions"]:
                    yield case, str(history), order, world, action


def locations(cell, experiment=LEGACY):
    case, history, order, world, action = cell
    folder = experiment.native / case / history / str(order)
    if case == "bund":
        folder = folder / world
    branch = folder / (world if case == "hall" else "reference") / action
    return folder, branch


def key(cell):
    return "/".join(map(str, cell))


def prepare(cell, experiment=LEGACY):
    case, history, order, world, action = cell
    folder, branch = locations(cell, experiment)
    panel = experiment.spec[case]
    if case == "hall":
        family = load(ROOT/"config/paper_b_blind_cohort.json")
        cfg = hall_config(int(history), order, family["duration_s"], family["hidden_rate"], family["booked"])
        cohort = dict(booked=family["booked"], hidden_rate=family["hidden_rate"], camera_half_width_m=20, destination=WORLDS)
        old_id = next(n for n, v in family["events"].items() if v["history_seed"] == int(history))
        old = experiment.native.parent/"branch_blind_cohort_20261123_v1"/"reference"/old_id/"order0"
        same_file(old/"hall.mm", folder/"hall.mm")
        same_file(HELPER, folder/HELPER.name)
        same_file(GATES, folder/GATES.name)
        snapshot(folder/"paper_b_service_allocation_sdk.py", hall_source())
        save(folder/"b5_settings.json", panel)
        save(folder/"cohort.json", cohort)
    else:
        old = ROOT/"artifacts/paper_b_baselines"
        parent = old/"bund_controls_20261118_v2"/history if history == "Hcheck" else old/"l3_dwell_action_cross_20261119_v1"/"native"/history/"ready"
        cfg = load(parent/"effective_config.json")
        if "control_s" in panel:
            cfg["control_s"] = panel["control_s"]
        timing = load(ROOT/"config/paper_b_l3_demand_action_cross.json")
        cfg.update(postcutoff_order=order, b5=panel, world_first_rates_up_down={"reference": timing["alternate_rates" if world == "both" else "baseline_rates"]},
                   remaining_dwell_at_cutoff_s={"reference": 30 if world == "both" else 0})
        for name in ("visitors.json", "behavior_layout.json"):
            same_file(parent/"geometry"/name, folder/"geometry"/name)
        same_file(GATES, folder/"source_snapshot"/GATES.name)
        snapshot(folder/"source_snapshot/paper_b_bund_direction_sdk.py", bund_source())
    save(folder/"effective_config.json", cfg)
    return cfg


def registration():
    resources = [PRESET, CONSOLE, GATES, Path(__file__), HELPER, ROOT/"artifacts/bund_behavior/bund_behavior.mm",
                 ROOT/"artifacts/bund_behavior/build_report.json", ROOT/"scripts/paper_b_b5_adapters.py"]
    sources = {str(p): sha(p) for p in resources}
    configs = {}
    for role in ("development", "evaluation"):
        setups = {}
        for cell in cells(role):
            folder, _ = locations(cell)
            if folder not in setups:
                prepare(cell)
                files = [p for p in folder.iterdir() if p.is_file() and p.suffix in (".mm", ".json", ".py")]
                for child in ("geometry", "source_snapshot"):
                    if (folder/child).exists():
                        files.extend(p for p in (folder/child).iterdir() if p.is_file())
                setups[folder] = {p.relative_to(folder).as_posix(): sha(p) for p in files}
            configs[key(cell)] = setups[folder]
    commit = SPEC["definition_commit"]
    blob = subprocess.check_output(["git", "rev-parse", commit+":doc/framework/论文B核心问题与数学方案.md"], cwd=ROOT, text=True).strip()
    save(OUT/"registration.json", dict(spec=SPEC, framework_blob=blob, massmotion="11.0.12.0", inputs=sources, cases=configs))


def execute(cell, role, experiment=LEGACY):
    case, history, order, world, action = cell
    folder, path = locations(cell, experiment)
    receipt = experiment.output/"receipts"/role/(key(cell)+".json")
    cfg = load(folder/"effective_config.json")
    database = path/("result.mmdb" if case == "hall" else "behavior.mmdb")
    if receipt.is_file():
        r = load(receipt)
        if (r["config"] != sha(folder/"effective_config.json") or sha(database) != r["database"]
                or any(sha(path/n) != h for n,h in r["outputs"].items())):
            raise ValueError("Changed native receipt " + str(path))
        return
    if path.exists():
        relative = path.resolve().relative_to(experiment.native)
        if relative.parts[0] != case or relative.parts[-1] != action:
            raise ValueError("Unexpected interrupted branch")
        dest = experiment.native/"interrupted"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")/relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        path.rename(dest)
    if case == "hall":
        meta = hall_branch(folder, cfg, (world, action))
        history_hash, minimum = meta["full_history_sha256"], meta["min_active"]
        outputs = ["native.json", "process.json", "cohort_ids.json"]
    else:
        run = path/"run_config.json"
        save(run, dict(output_dir=str(path), t0_s=cfg["cutoff_s"], history_s=cfg["history_s"], world="reference", control=action))
        run_one(folder, run)
        meta = load(path/"run_report.json")
        history_hash, minimum = meta["history_sha256"], meta["minimum_active"]
        outputs = ["run_report.json", "process_report.json", "b5_regions.csv", "b5_crossings.csv"]
        if cfg["b5"].get("record_link_census"):
            outputs.append("b5_link_census.csv")
    with sqlite3.connect(database.as_uri()+"?mode=ro", uri=True) as db:
        low, length = db.execute("select min(PopulationCount), count(*) from Population").fetchone()
        if db.execute("pragma quick_check").fetchone()[0] != "ok":
            raise ValueError("Native SQLite integrity failure")
    if min(low, minimum) <= experiment.spec["minimum_exclusive"] or length != meta["final_second"]:
        raise ValueError("Native population or length mismatch")
    outputs.extend(["b5_events.csv", "b5_gates.csv", "frames.csv"])
    save(receipt, dict(case=cell, history=history_hash, database=sha(database), minimum=min(low, minimum), frames=length,
                       config=sha(folder/"effective_config.json"), outputs={n:sha(path/n) for n in outputs}))
    print("completed",key(cell),flush=True)


def run(role, workers):
    registration()
    if role == "evaluation":
        prediction = load(OUT/"prediction_seal.json")
        if prediction["registration"] != sha(OUT/"registration.json") or prediction["predictions"] != sha(OUT/"predictions.json"):
            raise ValueError("Evaluation needs its frozen predictions")
    tasks = list(cells(role))
    with (OUT/(role+".lock")).open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(lambda c: execute(c, role), tasks))
        seals = {key(c): sha(OUT/"receipts"/role/(key(c)+".json")) for c in tasks}
        for case, history, order in {c[:3] for c in tasks}:
            digests = {load(OUT/"receipts"/role/(key(c)+".json"))["history"] for c in tasks if c[:3] == (case,history,order)}
            if len(digests) != 1:
                raise ValueError("The paired native prefixes differ")
        save(OUT/(role+"_seal.json"),dict(registration=sha(OUT/"registration.json"), files=seals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["development", "predict", "evaluation", "score"])
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.phase == "predict":
        from predict_paper_b_b5_network import predict
        predict()
    elif args.phase == "score":
        from score_paper_b_b5_network import score
        score()
    else:
        run(args.phase, args.workers)
