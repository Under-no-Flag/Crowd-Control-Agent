"""Verify sealed Paper B branch-family decisions and native query receipts."""
import argparse

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, sha


PRESET = ROOT / "config/paper_b_branch_family_validation.json"


def receipts(trace, bank, confirm, budget, one_stage):
    cost = {}
    for phase, adapter, seed_key in (("search", bank, "seed"), ("confirmation", confirm, "replicate")):
        calls = trace[phase]["trace"]
        keys = {(r["world"], r["action"], r[seed_key]) for r in calls}
        if len(calls) != trace[phase]["used"] or len(keys) != len(calls):
            raise ValueError("Query trace does not match its receipts")
        for r in calls:
            expected = adapter.query(r["world"], r["action"], r[seed_key])
            if r["J"] != expected["J"] or list(r["g"]) != expected["g"]:
                raise ValueError("Query receipt differs from native branch")
        limit = (budget["search"] + budget["confirmation"] if phase == "search" else 0) if one_stage else budget[phase]
        if len(keys) > limit:
            raise ValueError("Registered query budget exceeded")
        cost[phase] = len(keys)
    return dict(**cost, total=sum(cost.values()))


def verify_seal(folder):
    seal = load(folder/"decision_seal.json")
    for name, expected in seal["inputs"].items():
        path = ROOT/name
        if not path.is_file() or sha(path) != expected:
            raise ValueError(f"Changed or missing decision input: {name}; use the original code snapshot")
    for name, expected in seal["outputs"].items():
        if sha(folder/name) != expected:
            raise ValueError(f"Changed decision output: {name}")
    return seal


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    protocol = load(PRESET)
    parser.add_argument("family", choices=tuple(protocol["families"]))
    folder = ROOT / protocol["families"][parser.parse_args().family]
    if not (folder/"decision_seal.json").is_file():
        parser.error("Decision generation was retired; use the original code snapshot")
    verify_seal(folder)
    print("Verified signed decisions", folder, flush=True)
