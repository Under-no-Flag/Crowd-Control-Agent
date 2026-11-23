"""Publish histories, then simulate independent MassMotion futures after decision freeze."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump, sha
from probe_paper_b_history_transfer import features
from run_paper_b_advance_commitments import native, sources


CONFIG = ROOT / "config/paper_b_residual_experiment.json"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def make_native_config(base, event, phase):
    config = dict(base, seed=event["history_seed"], postcutoff_order_seed=event["order"],
                  history_requests_per_side_s=0, history_rates_per_side=[n for n in event["blocks"] for _ in range(10)])
    if phase == "public":
        return dict(config, evaluation_s=1, internal_request_window_s=0, external_arrival_window_s=0,
                    world_requests_per_s={"probe": [0, 0]}, remaining_dwell_s={"probe": 0},
                    admission_capacity_per_s={"baseline": [4, 4]})
    low, high = event["booked"][0], event["total"] - event["booked"][1]
    return dict(config, world_requests_per_s={"low": [low, event["total"]-low],
                                               "high": [high, event["total"]-high]},
                remaining_dwell_s=dict(zip(("low", "high"), event["delays"], strict=True)))


def independent_cells(directory, cfg):
    result = {}
    for world, rates in cfg["world_requests_per_s"].items():
        result[world] = {}
        for action, capacity in cfg["admission_capacity_per_s"].items():
            branch = directory / world / action
            with (branch / "frames.csv").open(newline="") as f:
                frames = [{k: int(v) for k,v in row.items()} for row in csv.DictReader(f)]
            if min(r["active"] for r in frames) <= 5000 or len(frames) != cfg["evaluation_s"] + 1:
                raise ValueError("Population or horizon mismatch")
            pending = []
            for r in frames[1:]:
                backlog = r["requests_a"] + r["requests_b"] - r["completed_a"] - r["completed_b"]
                if backlog != sum(r[k] for k in ("approaching","walking","q_a","q_b")):
                    raise ValueError("Unbalanced requests")
                if [r["service_limit_a"], r["service_limit_b"]] != capacity:
                    raise ValueError("Unapplied action")
                pending.append(backlog)
            result[world][action] = dict(J=sum(pending), pending_at_end=pending[-1],
                peaks=[max(r["q_"+side] for r in frames[1:]) for side in ("a","b")],
                minimum_population=min(r["active"] for r in frames), rates=rates,
                frames_sha256=sha(branch / "frames.csv"), database_sha256=sha(branch / "result.mmdb"))
    return result


def run(config_path, phase):
    spec = load(config_path)
    out, bank = ROOT / spec["output"], ROOT / spec["bank"]
    root = Path(spec["native_root"])
    base = load(bank / "design.json")["physical_config"]
    registration = dict(config_sha256=sha(config_path), bank_design=sha(bank / "design.json"),
                        native_sources=sources(), reference_generator=sha(Path(__file__)))
    if (out / "design_seal.json").exists():
        if load(out / "design_seal.json") != registration:
            raise ValueError("Frozen design changed: use a separate experiment directory")
    elif phase == "public":
        dump(out / "design_seal.json", registration)
    else:
        raise FileNotFoundError("Public design required first")
    if phase == "reference":
        seal = load(out / "decision_seal.json")
        if sha(out / "decisions.json") != seal["decisions"] or seal["design"] != sha(out / "design_seal.json"):
            raise ValueError("A signed decision set is required before reference simulation")
        if sha(out / "public.json") != seal["public"]:
            raise ValueError("Public packet changed after the decision")
    output = {}
    for event in spec["prospective"]:
        h = event["id"]
        cfg = make_native_config(base, event, phase)
        directory = root / phase / h
        directory.parent.mkdir(parents=True, exist_ok=True)
        signature = native(directory, cfg)
        if phase == "public":
            output[h] = dict(history=signature, features=features(directory / "public_positions.csv.gz"),
                             booked=event["booked"], total=event["total"], issue=cfg["cutoff_s"], available_at=cfg["cutoff_s"])
        else:
            if signature != load(out / "public.json")[h]["history"]:
                raise ValueError(f"Reference history changed for {h}")
            output[h] = independent_cells(directory, cfg)
        print(phase, h, flush=True)
    dump(out / f"{phase}.json", output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("public","reference"))
    cli.add_argument("--config", type=Path, default=CONFIG)
    args = cli.parse_args()
    run(args.config, args.phase)
