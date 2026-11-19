"""Replay study A with a common simulator-second allowance including history screening."""
import argparse
import hashlib
import sqlite3
from pathlib import Path
from statistics import mean
from time import perf_counter

from experiment_paper_b_baselines import load, native_cell
from experiment_paper_b_transfer_actions import seal_check
from paper_b_baseline_decisions import decide
from paper_b_pilot import ROOT, dump
from probe_paper_b_history_transfer import extract, features


BASE = ROOT / "artifacts/paper_b_baselines"
TRANSFER = BASE / "transfer_actions_20261118_v1"
ARCHIVE = BASE / "dev_20261118_v1"
REG = ROOT / "config/paper_b_screening_cost.json"


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cost(branch):
    r = load(branch / "native.json")
    p = load(branch / "process.json")
    assert r["success"] and not r["issues"] and r["min_active"] > 5000 and p["exit_code"] == 0
    with sqlite3.connect((branch / "result.mmdb").as_uri() + "?mode=ro", uri=True) as db:
        count, minimum = db.execute("select count(*),min(PopulationCount) from Population").fetchone()
    assert count == r["final_second"] and minimum > 5000
    return {"seconds": count, "elapsed": p["elapsed_s"]}


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    reg = load(REG)
    dump(out / "registration.json", reg)
    seal_check(TRANSFER)
    transfer = load(TRANSFER / "registration.json")
    spec = load(ARCHIVE / "registration.json")
    cal = load(TRANSFER / "public/calibration.json")
    rates = list(transfer["priors"])
    actions = spec["action_order"]
    centre_cost = []
    for rate, folder in transfer["priors"].items():
        setting = load(ARCHIVE / folder / "effective_config.json")
        start = perf_counter()
        value, raw = extract(out, int(rate), setting["seed"], setting)
        end = perf_counter()
        assert value == cal["centres"][rate]
        expected = load(ARCHIVE / folder / "replay_verification.json")["branches"][0]
        assert raw == expected["public_archive_sha256"]
        directory = out / f"r{rate}_s{setting['seed']}"
        centre_cost.append(dict(rate=rate, **cost(directory / "probe/baseline"),
                                full_replay_elapsed=end-start, public_sha256=raw))
    calibration = [cost(ARCHIVE / "history_transfer" / f"r{r['rate']}_s{r['seed']}" / "probe/baseline")
                   for r in cal["calibration"]]
    seeded = {(r["rate"], r["seed"]) for r in cal["calibration"]}
    assert len(calibration) == len(seeded) == 6
    work = {}
    price = {}
    for rate, folder in transfer["priors"].items():
        d = ARCHIVE / folder
        setting = load(d / "effective_config.json")
        for world in transfer["worlds"]:
            work[rate, world] = {a: native_cell(d / world / a, setting, a, spec) for a in actions}
            price[rate, world] = [cost(d / world / a) for a in actions]
    unit_costs = {sum(p["seconds"] for p in costs) for costs in price.values()}
    assert len(unit_costs) == 1
    unit = unit_costs.pop()
    dump(out / "meter.json", dict(history_centres=centre_cost, offline_calibration=calibration,
                                  action_worlds={str(k): v for k, v in price.items()}, world_unit=unit))
    predictions = []
    for public in sorted((TRANSFER / "public").glob("*.csv.gz")):
        start = perf_counter()
        value = features(public)
        selected = [r for r in rates if all(abs(a-b) <= w for a, b, w in zip(value, cal["centres"][r], cal["widths"]))]
        extract_time = perf_counter()-start
        for arm in reg["arms"]:
            fee = [] if arm == "coarse" else centre_cost
            if arm == "filtered_cold_fit":
                fee = fee + calibration
            replay_seconds = sum(p["seconds"] for p in fee)
            for allowance in sorted(set(reg["common_native_seconds"])):
                assert allowance >= replay_seconds
                quota = (allowance-replay_seconds)//unit
                admitted = rates if arm == "coarse" else selected
                world_set = [(r, w) for r in admitted for w in transfer["worlds"]]
                result = decide(world_set, actions, work.__getitem__, "stratified", [0, 1], quota, None)
                queried = [p for w in result["queries"] for p in price[w]]
                spent = replay_seconds + sum(p["seconds"] for p in queried)
                assert spent <= allowance and len(queried) == result["branch_queries"]
                predictions.append(dict(history=public.name.split(".")[0], arm=arm, allowance=allowance,
                                        charge=spent, history_charge=replay_seconds, feature_elapsed=extract_time,
                                        serial_native_elapsed=sum(p["elapsed"] for p in fee+queried), **result))
    dump(out / "predictions.json", predictions)
    dump(out / "seal.json", {p: file_hash(out / p) for p in ("predictions.json", "registration.json", "meter.json")})


def score(out):
    for path, digest in load(out / "seal.json").items():
        assert file_hash(out / path) == digest
    evaluation = load(TRANSFER / "new_evaluator_cells.json")
    spec = load(ARCHIVE / "registration.json")
    default = spec["default_action"]
    rows = []
    for row in load(out / "predictions.json"):
        cells = evaluation[row["history"]].values()
        action = row["action"] or default
        loss = [w[action]["J"]-w[default]["J"] for w in cells]
        harm = [w[action]["peak"] > spec["max_queue_per_side_people"] or d > spec["material_loss_person_s"]
                for w, d in zip(cells, loss)]
        rows.append(dict(**row, executed=action, delta=mean(loss), harm=mean(harm) if row["action"] else None))
    dump(out / "scored.json", rows)
    table = []
    for arm, limit in sorted({(r["arm"], r["allowance"]) for r in rows}):
        group = [r for r in rows if (r["arm"], r["allowance"]) == (arm, limit)]
        direct = [r["harm"] for r in group if r["action"]]
        table.append(dict(arm=arm, limit=limit, histories=len(group), direct=len(direct),
                          conditional_harm=mean(direct) if direct else None, executed_delta=mean(r["delta"] for r in group),
                          mean_native_seconds=mean(r["charge"] for r in group),
                          mean_serial_native_elapsed=mean(r["serial_native_elapsed"] for r in group)))
    dump(out / "summary.json", table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["run", "score"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    {"run": run, "score": score}[args.phase](args.output.resolve())
