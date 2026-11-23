"""Replay Paper B decision branches against the existing paired native library."""
import argparse
from pathlib import Path

from build_paper_b_residual_bank import publish
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, sha
from run_paper_b_residual_reference import CONFIG
from run_paper_b_residual_validation import NativeBank, physical_grid, public_pool, run_policy


OUTPUT = ROOT / "artifacts/paper_b_baselines/branch_scenarios_20261123_v1"
# Each row gives the source public packet, optional replacement booking lower bounds,
# expected primary / limited status, and expected action (None means no direct issue).
CASES = [
    ("history_mismatch", "F02", None, "no_compatible_scenario", "no_compatible_scenario", None),
    ("direct_b", "P01", None, "direct", "direct", "allocate_b"),
    ("direct_a", "P02", None, "direct", "direct", "allocate_a"),
    ("retain", "G02", None, "direct", "direct", "baseline"),
    ("rank", "F01", [8, 4], "ranked", "ranked", "allocate_a"),
    ("conditional", "F01", None, "conditional", "conditional", None),
    ("capacity", "G01", None, "capacity_alert", "capacity_alert", None),
    ("budget_undecided", "F01", [3, 4], "conditional", "unresolved", None),
    ("budget_no_common", "F01", [4, 3], "conditional", "no_common", None),
]


def replay(out):
    spec = load(CONFIG)
    bank_dir = ROOT / spec["bank"]
    calibration = ROOT / spec["calibration"]
    audit = load(bank_dir / "audit.json")
    paths = [CONFIG, calibration, Path(__file__), bank_dir / "audit.json"]
    for name, expected in audit["hashes"].items():
        path = bank_dir / name
        if sha(path) != expected:
            raise ValueError(f"Sealed native bank changed: {path}")
        paths.append(path)

    packets = {}
    for preset in (CONFIG, ROOT/"config/paper_b_residual_matched_load.json",
                   ROOT/"config/paper_b_residual_known_direction.json"):
        folder = ROOT / load(preset)["output"]
        seal_file = folder / "decision_seal.json"
        public = folder / "public.json"
        seal = load(seal_file)
        if sha(public) != seal["public"]:
            raise ValueError(f"Sealed public observations changed: {public}")
        if sha(preset) != seal["inputs"][preset.relative_to(ROOT).as_posix()]:
            raise ValueError(f"Sealed preset changed: {preset}")
        paths.extend((preset, seal_file, public))
        packets.update(load(public))
    primary_seal = load(ROOT/spec["output"]/"decision_seal.json")
    for name, expected in primary_seal["inputs"].items():
        if (name.startswith("scripts/") or ROOT/name == calibration) and sha(ROOT/name) != expected:
            raise ValueError(f"Registered policy or calibration changed: {name}")
        if name.startswith("scripts/"):
            paths.append(ROOT/name)

    design = load(bank_dir / "design.json")
    terminal = spec["loss"]["terminal_pending_s"]
    risk = spec["risk"]
    bank, final = (NativeBank(bank_dir, role, design, terminal) for role in ("search", "confirmation"))
    coarse, proofs = physical_grid(design, terminal)
    widths = load(calibration)["widths"]
    settings = {k:v for k,v in spec["search"].items() if k != "method"}
    settings.update(z=risk["z"], epsilon_loss=spec["loss"]["material_person_s"])
    results = []
    for name, source, booked, primary, limited, action in CASES:
        packet = packets[source].copy()
        if booked is not None:
            packet["booked"] = booked
        worlds, distance = public_pool(packet, design, widths)
        for budget in spec["budgets"]:
            expected = {"primary":primary, "limited":limited}[budget["name"]]
            decision, traces = run_policy("residual",worlds,packet,design,coarse,proofs,
                                          bank,final,settings,budget,risk)
            if (decision["status"],decision["action"]) != (expected,action):
                raise AssertionError(f"{name}/{budget['name']}: {decision['status']}, {decision['action']}")
            if expected=="ranked" and (set(decision["menu"])!={"baseline","allocate_a"}
                    or decision["regrets"]["allocate_a"]!=0 or decision["regrets"]["baseline"]<=0):
                raise AssertionError("Expected both choices certified, A preferred by minimax regret")
            if expected=="conditional" and not decision["conditions"]:
                raise AssertionError("Missing a verifiable conditional action")
            if expected=="no_common" and set(decision["rejected"])!=set(design["actions"]):
                raise AssertionError("Each globally rejected control needs a recorded counterexample")

            purchases = {}
            for role, index in (("search","seed"),("confirmation","replicate")):
                calls = traces[role]["trace"]
                keys = [(c["world"],c["action"],c[index]) for c in calls]
                if len(set(keys)) != len(calls) or len(calls)!=traces[role]["used"] or len(calls)>budget[role]:
                    raise AssertionError(f"{name}/{role}: unequal accounting or repeated purchase")
                purchases[role] = [dict(world=w,action=a,order_seed=design[f"{role}_seeds"][i])
                                   for w,a,i in keys]
            results.append(dict(case=name, source_packet=source, booking_modified=booked is not None,
                public_packet=packet, compatible_worlds=worlds, public_distance=distance,
                budget=budget, expected_status=expected, decision=decision,
                used={role:len(calls) for role,calls in purchases.items()}, purchases=purchases,
                confirmation_cells=traces["confirmation"].get("cells",{})))
    data = dict(evidence="Post-hoc development replay on existing native working and confirmation samples. "
                         "In three F01 packets only the public booking lower bounds were replaced. "
                         "This replay generates no new native runs or independent reference scores.",
                source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in paths},
                minimum_archived_population=audit["minimum_population"], results=results)
    out.mkdir(parents=True,exist_ok=True)
    publish(out/"replay.json",data)
    print(f"{len(results)} decisions verified: {out / 'replay.json'}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=OUTPUT)
    replay(parser.parse_args().output_dir.resolve())
