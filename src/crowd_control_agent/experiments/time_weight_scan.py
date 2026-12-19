"""Time preferences. No native, fitting, network, or cache-fill endpoints."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import gzip
import json
import lzma
from pathlib import Path
from zipfile import ZipFile

from ..analysis.time_cost_projection import per_person, price
from ..analysis.v4_panels import read_bank, restore_history, rotations
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, freeze, read, sha
from .paper_b_p0 import policy, source_versions, verify
from .track_a.phase3_core import plain
from .v4_replay import get_macro, save_tables

EXPECTED = "ee575bde715e79bcac6a0a7dbf3101f8558329d34be4fbfec867a1cdeaedafbe"


def dependencies():
    package = Path(__file__).resolve().parents[1]
    return {
        **source_versions(),
        **{
            k: sha(package / k)
            for k in (
                "analysis/time_cost_projection.py",
                "analysis/qualification_structure.py",
                "experiments/time_weight_scan.py",
                "experiments/paper_b_p0.py",
            )
        },
    }


def config(args, p):
    if digest(p) != EXPECTED or args.stage not in ("plan", "verify", "collect", "score"):
        raise ValueError("Only the registered offline time-weight scan is supported")
    if any(
        getattr(args, k, None) is not None
        for k in ("initializer", "assessment", "policy", "config", "dispatch_config", "frozen_workspace")
    ):
        raise ValueError("No overrides in the registered scan")
    if args.workers is not None and args.workers < 1:
        raise ValueError("Positive worker count required")
    root = args.workspace
    verify(root, p["files"])
    presets = root / "config/experiments/presets"
    prev = read(presets / "paper_b_p0.json")
    verify(root, prev["inputs"])
    one = read(presets / "paper_b_qualification_replay.json")
    verify(root, {one[k]: one[k + "_sha256"] for k in ("decision_ledger", "truth_pairs")})
    cap = read(root / "config/experiments/fuzimiao/cap_b3.json")
    if p["terminal_s"] != cap["terminal_weight_s"] or set(one["panels"]["fzm"]["hurdles"].values()) != {
        p["hurdle_travel_s"]
    }:
        raise ValueError("Unexpected price basis")
    return (
        one,
        read(presets / "paper_b_v4_replay.json"),
        read(root / "config/experiments/protocols/paper_b_primary_method_freeze.json"),
    )


def load_inputs(ref, p, one, cfg):
    if ref is None or not ref.is_dir():
        raise ValueError("Provide --reference with the verified input folder")
    seen = {
        str(f.relative_to(ref)): sha(f) for f in ref.rglob("*") if f.is_file() and not f.name.startswith(".")
    }
    if digest(seen) != p["provenance"]["inputs_digest"]:
        raise ValueError("Changed time-scan projection")
    panel = json.loads(gzip.decompress((ref / "panel.json.gz").read_bytes()))
    costs = json.loads(lzma.decompress((ref / "costs.json.xz").read_bytes()))
    if digest(panel) != p["provenance"]["panel_digest"] or costs["sources"] != p["provenance"]["archives"]:
        raise ValueError("Changed registration")
    for k in ("pool", "truth"):
        if panel[k] != one["panels"]["fzm"][k] or costs["sources"][k] != panel[k]:
            raise ValueError("Unregistered Stage 1 panel")
    parts = costs["panels"]
    audit = Counter()
    for hid, h in panel["histories"].items():
        for kind, items in (("pool", h["worlds"]), ("truth", h["truth"])):
            for cell, (seed, r) in zip(items, parts[kind][hid], strict=True):
                if seed != cell["seed"] or len(r) != 6:
                    raise ValueError("Mispaired history")
                for i, x in enumerate(r):
                    per_person(x, cell["actions"][f"u{i}"][0])
                    audit[kind] += 1
    banks = {}
    for k in p["banks"]:
        z = read_bank(ref, k, cfg["archive_sha256"][k])
        if z["source"]["score_manifest_sha256"] != costs["sources"][k]:
            raise ValueError("Development archive changed")
        banks[k] = z["parts"]
        for part in banks[k]:
            h = restore_history(k, part)
            for order, panel0 in enumerate(h.outcomes):
                for j, world in enumerate(h.task.pool):
                    seed, r = parts[k][h.task.history_id][f"{order}/{j}"]
                    if seed != h.native_seeds[order] or len(r) != 6:
                        raise ValueError("Development order mismatch")
                    for i, x in enumerate(r):
                        per_person(x, panel0[world.world_id][f"u{i}"].J)
                        audit[k] += 1
    if audit != dict(pool=4608, truth=720, fzm_p2_dev=3456, fzm_6r5o_vdi=2160):
        raise ValueError("Incomplete cost projection")
    return panel, parts, banks, dict(audit)


def reprice(h, parts, alpha):
    """Only replace the price field of the paid lookup. Unqueried arms stay behind the backend."""
    if alpha == 1:
        return h
    outcomes = []
    for o, panel in enumerate(h.outcomes):
        out = {}
        for j, world in enumerate(h.task.pool):
            w = world.world_id
            seed, r = parts[f"{o}/{j}"]
            if seed != h.native_seeds[o]:
                raise ValueError("Wrong order")
            out[w] = {
                a: replace(y, J=price(per_person(r[int(a[1:])], y.J), alpha)) for a, y in panel[w].items()
            }
        outcomes.append(out)
    return replace(h, outcomes=tuple(outcomes))


def replay(job):
    bank, part, n, parts, alpha, ref, methods, cfg, fit, primary = job
    h = reprice(restore_history(bank, part, n), parts, alpha)
    reg = builtin_method_registry(include_v22=True, include_v3=True, include_v4=True)
    rule = Rule(**cfg["thresholds"])
    radii = fit.get(h.task.scene_id, {})
    radius = radii.get(h.task.history_id, radii.get("all", 2.0))
    count = len(h.native_seeds)
    rows = []
    for r in [1] if count == 3 else [1, 2]:
        for orders in rotations(count, r):
            s, c, e = orders
            macro = get_macro(part["tasks"][s if h.order_tasks else 0], ref / "public", n)
            decisions = {m: policy(m, reg, h, macro, orders, cfg, rule, radius, primary) for m in methods}
            rows.append(
                dict(
                    alpha=alpha,
                    bank=bank,
                    history=h.task.history_id,
                    n=n,
                    confirm=r,
                    search=s,
                    review_orders=c,
                    eval_orders=e,
                    decisions=decisions,
                )
            )
    return plain(rows)


def fold_id(r):
    return tuple(r[k] for k in ("bank", "history", "n", "confirm", "search"))


def check_replays(rows, p, root):
    with ZipFile(next(root / k for k in p["files"] if "_P0" in k)) as z:
        orig = json.loads(gzip.decompress(z.read("evidence/traces.json.gz")))
    base = {fold_id(r): r for r in orig if r["bank"] in p["banks"]}
    seen = set()
    changes = 0
    for row in rows:
        a, k = row["alpha"], fold_id(row)
        if (a, k) in seen or a not in p["weights"] or k not in base:
            raise ValueError("Unexpected replay")
        seen.add((a, k))
        if set(row["decisions"]) != set(p["methods"]) or any(
            row[f] != base[k][f] for f in ("eval_orders", "review_orders")
        ):
            raise ValueError("Inconsistent rotations")
        for m, d in row["decisions"].items():
            fixed = base[k]["decisions"][m]
            if d["eval_leaks"] or len(d["calls"]) > p["budget"]:
                raise ValueError("Paid query mismatch")
            if a == 1 and any(d[f] != fixed[f] for f in ("calls", "ids", "action", "conditional", "grade")):
                raise ValueError(f"Original P0 decision changed: {k} {m}")
            changes += int(d["action"] != fixed["action"] or set(d["ids"]) != set(fixed["ids"]))
    if len(base) != 72 or len(seen) != 72 * len(p["weights"]):
        raise ValueError("Incomplete replay grid")
    return changes


def command(args, preset):
    p = preset
    one, cfg, primary = config(args, p)
    result = dict(native_runs=0, weights=p["weights"], budget=p["budget"])
    if args.stage == "plan":
        return {**result, "panels": p["provenance"]["archives"], "methods": p["methods"]}
    ref = args.reference
    panel, parts, banks, audit = load_inputs(ref, p, one, cfg)
    result["verified_branches"] = audit
    if args.stage == "verify":
        return result
    if not args.out or args.out.resolve().is_relative_to(ref.resolve()):
        raise ValueError("Provide --out separately from --reference")
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    evidence = out / "evidence"
    versions = dependencies()
    if args.stage == "collect":
        evidence.mkdir(exist_ok=True)
        fit = read(ref / "fit.json")
        jobs = []
        for a in p["weights"]:
            for bank, archive in banks.items():
                for part in archive:
                    hid = part["tasks"][0]["history_id"]
                    for n in [32, 96] if bank == "fzm_p2_dev" else [12]:
                        jobs.append(
                            (bank, part, n, parts[bank][hid], a, ref, p["methods"], cfg, fit, primary)
                        )
        workers = args.workers or 1
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows = [row for batch in pool.map(replay, jobs) for row in batch]
        changes = check_replays(rows, p, args.workspace)
        if versions != dependencies():
            raise ValueError("Changed source during collection")
        traces = save_tables(dict(traces=rows), evidence)
        freeze(
            evidence / "replay.json",
            dict(preset=p, code=versions, files=traces, workers=workers, native_runs=0),
        )
        return {
            **result,
            "folds": len(rows),
            "changed_vs_original": changes,
            "policies": len(rows) * len(p["methods"]),
        }
    from ..analysis.time_weight_scan import analyze

    receipt = read(evidence / "replay.json")
    path = evidence / "traces.json.gz"
    if (
        receipt["preset"] != p
        or receipt["code"] != versions
        or sha(path) != receipt["files"][path.name]["sha256"]
    ):
        raise ValueError("Unexpected replay provenance")
    rows = json.loads(gzip.decompress(path.read_bytes()))
    check_replays(rows, p, args.workspace)
    tables = analyze(args.workspace, p, one, cfg, panel, parts, banks, rows)
    scored = out / "scored"
    scored.mkdir(exist_ok=True)
    files = save_tables(tables, scored)
    freeze(
        scored / "run.json",
        dict(
            native_runs=0,
            replay=sha(evidence / "replay.json"),
            files=files,
            analysis=sha(Path(__file__).parents[1] / "analysis/time_weight_scan.py"),
        ),
    )
    return {**result, "tables": {k: v["rows"] for k, v in files.items()}}
