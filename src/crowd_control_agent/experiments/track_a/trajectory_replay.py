"""Rebuild explicitly selected native branches from a read-only registered bank."""

import sys
from ...config.experiment import identifier
from ...provenance import digest, exclusive, freeze, read, sha
from .common import require


def command(args, preset):
    if args.stage == "report":
        from ...analysis.bridge_heatmaps import report

        return report(args, preset)
    if args.stage == "collect":
        from ...analysis.trajectory_grid import collect

        require(args.out is not None, "Use --out with the replay root")
        src = identifier(preset["source_preset"])
        cfg = read(args.workspace / "config/experiments/presets" / (src + ".json"))
        cap = read(args.workspace / cfg["capacity_config"])
        return collect(args.out / identifier(preset["id"]), cap["density_cell_m"], preset)

    from . import fuzimiao as fzm
    from .phase3_core import provenance

    require(args.stage in ("plan", "run", "verify"), "Use plan, run or verify")
    require(args.out is not None and args.workers in (None, 1, 2), "Use --out and 1 or 2 workers")
    root = args.workspace.resolve()
    src = identifier(preset["source_preset"])
    bank = (root / "native_banks" / src).resolve()
    out = (args.out / identifier(preset["id"])).resolve()
    require(not out.is_relative_to((root / "native_banks").resolve()), "Keep replay outside native banks")
    cfg = read(root / "config/experiments/presets" / (src + ".json"))
    reg = read(bank / "bank_registration.json")
    require(
        cfg["adapter"] == preset["adapter"] == reg["adapter"] == "fzm_v3"
        and reg["id"] == cfg["id"] == src
        and reg["stage_mode"] == "track_a_bank",
        "Wrong bank",
    )
    wine = sys.platform == "linux"
    threads = 1 if wine else fzm.THREADS
    require(all(reg[k] == v for k, v in provenance(root, cfg, threads).items()), "Bank provenance mismatch")
    hid, oi = identifier(preset["history"]), preset["order"]
    require(type(oi) is int and 0 <= oi < reg["orders"], "Invalid order")
    hist = next(h for h in read(root / cfg["histories_file"])["histories"] if h["id"] == hid)
    seed = hist[reg["seed_stream"] + "_seeds"][oi]
    scene, cap = (read(root / cfg[k]) for k in ("scene_config", "capacity_config"))
    geometry, _, layout, _ = fzm.compile_scene_and_layout(root, scene)
    actions = {a["id"]: a for a in scene["actions"]}
    jobs, expected = [], {}
    for wi in preset["worlds"]:
        require(type(wi) is int and 0 <= wi < reg["pool_size"], "Invalid world")
        source = bank / "scores" / hid / f"o{oi}" / f"w{wi}.json"
        row = read(source)
        require(
            (row["registration"], row["seed"], row["history_id"], row["world_index"], row["order_index"])
            == (digest(reg), seed, hid, wi, oi),
            "Stale source cell",
        )
        for aid in preset["actions"]:
            key = f"w{wi}_{identifier(aid)}"
            ref = row["receipts"][aid]
            job = fzm.build_job(
                root,
                scene,
                geometry,
                layout,
                hist,
                row["state"],
                seed,
                actions[aid],
                wine=wine,
                threads=threads,
                formal_benchmark_allowed=reg["formal_benchmark_allowed"],
                included_in_main_denominator=row["split"] != "ood",
            )
            require(digest(job) == ref["job_sha256"], f"Native job mismatch for {key}")
            require(key not in expected, "Duplicate branch")
            expected[key] = dict(
                source_sha256=sha(source),
                job_sha256=digest(job),
                state=row["state"],
                score=row["scores"][aid],
                facility=row["facility_summaries"][aid],
                products=ref["products"],
            )
            jobs.append((out / key, job))
    require(jobs, "Empty selection")
    plan = dict(
        preset=preset,
        bank=digest(reg),
        threads=threads,
        workers=args.workers or 1,
        seed=seed,
        retain_native=True,
        analysis_only=True,
        cells=expected,
    )
    if args.stage == "plan":
        return plan
    with exclusive(out):
        freeze(out / "plan.json", plan)
        if args.stage == "run":
            fzm._run_jobs(jobs, wine=wine, workers=plan["workers"])
        audit = {}
        for folder, job in jobs:
            ref = expected[folder.name]
            score, receipt, rows, _ = fzm.replay_track_a_branch(folder, job, cap)
            native = receipt["receipt"]
            same = {k: v == ref["products"][k] for k, v in receipt["products"].items()}
            audit[folder.name] = dict(
                score=score,
                score_match=score == ref["score"],
                facilities_match=rows == ref["facility"],
                matches=same,
                products=receipt["products"],
                receipt=native,
            )
        freeze(out / "verification.json", audit)
        for key, record in audit.items():
            require(
                record["score_match"]
                and record["facilities_match"]
                and all(record["matches"][k] for k in ("events.csv", "ledger.csv", "observations.json")),
                f"Reproduction mismatch for {key}, see verification.json",
            )
        return {k: v["matches"] for k, v in audit.items()}
