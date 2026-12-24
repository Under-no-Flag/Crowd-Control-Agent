"""Reconcile MassMotion timing trials and project the registered Bund facility taxonomy."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from pathlib import Path
import sys

from ...analysis.track_a_projection import project_order
from ...experiments.track_a import bund as b
from ...provenance import digest, freeze, read, sha
from .. import paper_b_reporting as report
from ..open_scene_metrics_v3 import Pair, Rule, pair_panel, soft_metrics


def _replay(out, key, job, capacity):
    folder = out / "t" / key
    score, receipt, rows, stats = b.replay_track_a_branch(folder, job, capacity)
    packet = b.extract_public_packet(folder, job)
    with (folder / "passages.csv").open() as stream:
        passages = [(int(i), ch, int(side), int(t), int(end))
                    for i, ch, side, t, end in list(csv.reader(stream))[1:]]
    cycles = [[0, 0] for _ in range(5)]
    for _, ch, side, t, _ in passages:
        if ch in ("N", "S") and 0 <= t < capacity["controls_s"] * job["fps"]:
            cycles[t // (120 * job["fps"])][side] += 1
    flows = {ch: b.audit.roll(passages, job["fps"], job["duration"], ch) for ch in ("N", "S")}
    record = b.core.plain(dict(score=score, receipt=receipt, facilities=rows, stats=stats,
                               packet_sha256=digest(packet), cycles=cycles, flows=flows))
    path = out / "scores" / key / "result.json"
    freeze(path, record)
    freeze(path.with_suffix(".sha256"), sha(path))
    return key


def panel(orders, spec, soft, rule):
    pairs = pair_panel(orders, spec, soft)
    base = next(iter(pairs.values())).baseline
    pairs["u0"] = Pair.compare(base, base, 0, soft, spec["epsilon_loss"])
    results = {}
    for action, pair in pairs.items():
        view = report.project_pair(pair, rule)
        if pair.action.missing or view.feasible is None:
            raise ValueError("Incomplete timing comparison")
        results[action] = dict(feasible=action != "u0" and view.feasible,
                               grade=view.grade if action != "u0" else "-",
                               reasons=list(view.reasons) if action != "u0" else [],
                               cost=pair.action.cost, delta=view.cost_delta,
                               hard=sorted(pair.hard), events=sorted(pair.action.events),
                               degraded=view.degraded_vs_baseline,
                               max_exceedance_ratio=view.max_exceedance_ratio)
    return results


def summarize(ctx, data, root):
    spec_file = root / report.FREEZE_RELPATH
    frozen = read(spec_file)
    actions = ctx.preset["actions"]
    spec = dict(frozen["scenes"]["bund"])
    units = ctx.adapter.capacity["resource_units"]
    hurdle = ctx.adapter.capacity["person_seconds_per_unit"]
    spec.update(actions=actions, hurdles={a: units[a] * hurdle for a in actions[1:]})
    rule = Rule(**frozen["evaluation_system"]["modes"]["M-Mitig"])
    menu = {f"{f}/{r['metric']}" for r in spec["facility_registry"] for f in r["facilities"]}
    soft = soft_metrics(menu, spec, "Tax-S")
    cells, groups = {}, {a: [] for a in actions}
    for hid in ctx.histories:
        orders = []
        for seed in ctx.preset["seeds"]:
            by_action = {a: data[f"{hid}/{seed}/{a}"] for a in actions}
            raw = dict(history_id=hid, seed=seed, platform="linux", simulation_threads=1,
                       scores={a: v["score"] for a, v in by_action.items()},
                       facility_summaries={a: v["facilities"] for a, v in by_action.items()})
            orders.append(project_order(raw, menu, set(actions), hid))
        pooled = panel(orders, spec, soft, rule)
        feasible = [a for a in actions if pooled[a]["feasible"]]
        cells[hid] = dict(feasible=feasible, pooled=pooled,
                          by_seed={str(o["seed"]): panel([o], spec, soft, rule) for o in orders})
        for a, v in pooled.items():
            groups[a].append(report.DecisionRecord(
                instance_id=hid, acted=a != "u0", has_opportunity=bool(feasible), feasible=v["feasible"],
                grade=v["grade"], hard_violated=bool(v["hard"]), any_violated=bool(v["events"]),
                degraded_vs_baseline=v["degraded"], legacy_harm=a != "u0" and (v["degraded"] or bool(v["hard"])),
                max_exceedance_ratio=v["max_exceedance_ratio"], baseline_cost=pooled["u0"]["cost"],
                actual_cost=v["cost"]))
    return dict(cells=cells, fixed={a: report.summarize_decisions(r) for a, r in groups.items()},
                freeze_sha256=sha(spec_file), ruleset="Tax-S/M-Mitig", hurdles=spec["hurdles"])


def evaluate(stage, out, ctx, work):
    root = ctx.adapter.workspace
    alignment = report.validate_freeze_alignment(root)
    execution = read(out / "execution.json")
    if (execution["preset"] != ctx.preset or execution["capacity"] != ctx.adapter.capacity
            or execution["protocol"] != ctx.protocol or execution["platform"] != "linux"
            or execution["threads"] != 1 or execution["jobs"].keys() != work.keys()
            or any(sha(root / k) != h for k, h in execution["sources"].items())):
        raise ValueError("Changed probe configuration or native sources")
    if stage == "evaluate":
        if sys.platform != "linux":
            raise ValueError("Replay on VDI before local verification")
        with ProcessPoolExecutor(max_workers=16) as pool:
            futures = []
            for key, job in work.items():
                if digest(b._native_job(job)) != execution["jobs"][key]:
                    raise ValueError("Job mismatch " + key)
                if not (out / "scores" / key / "result.sha256").exists():
                    futures.append(pool.submit(_replay, out, key, job, ctx.adapter.capacity))
            for f in as_completed(futures):
                print(f.result(), "replayed", file=sys.stderr, flush=True)
    data, prefixes, seals = {}, {}, {}
    for key, job in work.items():
        path = out / "scores" / key / "result.json"
        seals[key] = sha(path)
        if read(path.with_suffix(".sha256")) != seals[key]:
            raise ValueError("Changed replay " + key)
        rec = data[key] = read(path)
        receipt = rec["receipt"]
        if receipt["job_sha256"] != execution["jobs"][key]:
            raise ValueError("Changed native binding")
        seed = job["seed"]
        b.verify_receipt(receipt, seed, job["action"]["id"], 1, job["population_sha256"], "linux")
        prefix = [receipt["receipt"]["prefix_sha256"], rec["packet_sha256"]]
        if prefixes.setdefault(str(seed), prefix) != prefix:
            raise ValueError("Different pre-issue trajectories or camera packets " + key)
    summary = summarize(ctx, data, root)
    archive = dict(execution_sha256=sha(out / "execution.json"), alignment=alignment, prefixes=prefixes,
                   scores=seals, summary=summary, evaluation_sha256=sha(Path(__file__)))
    release = out / "release.json"
    if stage == "evaluate":
        freeze(release, archive)
        freeze(out / "release.sha256", sha(release))
    if read(out / "release.sha256") != sha(release) or digest(read(release)) != digest(archive):
        raise ValueError("Release mismatch")
    if stage == "evaluate" and not ctx.preset["retain_transient_native"]:
        for key in work:
            for name in ("people.mmdb", "samples.bin"):
                (out / "t" / key / name).unlink(missing_ok=True)
    return dict(branches=len(work), prefixes=len(prefixes), release=sha(release),
                feasible={k: row["feasible"] for k, row in summary["cells"].items()})
