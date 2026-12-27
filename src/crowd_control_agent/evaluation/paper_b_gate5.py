"""Joint release of the two prospective Track A banks, with offline B5 inference."""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import replace
from itertools import product
from pathlib import Path

from ..experiments import track_a_v4_blind as blind, track_a_v4_blind_bund as waterfront
from ..experiments import track_a_v4_campaign as campaign
from ..experiments.qualification_replay import require
from ..experiments.stage25_selection import AUDIT
from ..experiments.track_a import bund, lkf, phase3_core as core
from ..provenance import digest, exclusive, freeze, read, sha
from . import paper_b_reporting as report


def _preset(root, name):
    return read(root / "config/experiments/presets" / (name + ".json"))


def _context(root, scene):
    cfg = _preset(root, scene + "_ta_gate5")
    mod = waterfront if scene == "bund" else blind
    ctx, _, tasks = mod._bank(root, root / "native_banks", dict(scene=scene, tracks=["n00", "n15"]), 1)
    if scene == "bund":
        bund._load_r4_network(root, cfg)
    ctx = replace(ctx, preset=cfg, driver=(bund if scene == "bund" else lkf).driver())
    require(
        ctx.budgets == core.BUDGETS
        and cfg["primary_budget"] == 32
        and cfg["bootstrap_resamples"] == 10000
        and cfg["bootstrap_seed"] == 20261215
        and cfg["include_b5_proxy"]
        and cfg["stage_mode"] == "track_a_gate5_release"
        and ctx.tracks == {"n00": 0.0, "n15": 0.15}
        and not cfg.get("allow_non_linux_for_test")
        and len(tasks) == 48
        and len(ctx.histories) == 24,
        "Gate 5 registration mismatch",
    )
    return ctx, core.CacheOnlyBackend(ctx, tasks)


def _audit_row(row, task, budget, spec, backend, tag, cells):
    decision = core.MethodDecision(**row["decision"])
    paid = [tuple(k) for k in row["paid_keys"]]
    require(
        all(row.get(k) == v for k, v in AUDIT.items())
        and decision.ranked
        and decision.method_id == spec["method_id"]
        and row["budget"] == budget
        and decision.action in task.actions
        and row["history_id"] == task.history_id
        and row["queries_used"] == decision.queries_used == len(set(paid)) == len(paid) <= budget,
        "V4 decision or budget mismatch",
    )
    permitted = task.search_seeds[: 1 + spec["confirm_orders"]] if "confirm_orders" in spec else task.search_seeds
    for key, expected in zip(paid, row["cell_hashes"], strict=True):
        full = (tag, task.history_id, *key)
        require(key[2] in permitted, "Non-search seed")
        if full not in cells:
            cells[full] = backend.load(full)["cell_sha256"]
        require(cells[full] == expected, "Search receipt mismatch")


def _supplement(root, cfg, scene):
    for name in cfg["campaigns"]:
        spec = _preset(root, name)
        if scene in spec["scenes"]:
            frozen, doc = campaign._protocols(root, spec)
            campaign._validate(spec, frozen, doc)
            methods = {m["label"]: m for m in doc["methods"]}
            for b, tag, key in product(spec["budgets"], spec["tracks"], spec["methods"]):
                yield (
                    b,
                    tag,
                    methods[key],
                    {"supplement_sha256": spec["expected_supplement_sha256"]},
                )


def _audit(root, ref, cfg, scene, frozen, ctx, backend):
    ledger = read(root / cfg["scenes"][scene])
    custody = ledger["archive_custody_sha256"]
    vault = ctx.path("truth_archive")
    truth_hash = sha(vault / "truth_evaluation.json")
    bank_hash = sha(ctx.path("val_bank_archive") / "track_a_evaluation.json")
    checkpoint = sha(ctx.path("b5_checkpoint"))
    require(checkpoint == custody["b5_checkpoint"], "Checkpoint mismatch")
    extra = {}
    if scene == "bund":
        tree = hashlib.sha256()
        for p in sorted(vault.rglob("*")):
            if p.is_file():
                tree.update(f"{p.relative_to(vault)} {sha(p)}\n".encode())
        require(
            tree.hexdigest() == custody["bund_ta_val_truth_archive_index"]
            and bank_hash == custody["bund_ta_val_evaluation_sealed"],
            "Bund custody mismatch",
        )
        spec = _preset(root, "bund_ta_val_v4_search")
        waterfront._addendum(root, spec, frozen)
        extra = {"addendum_sha256": spec["expected_addendum_sha256"]}
    else:
        require(
            truth_hash == custody["lkf_ta_val_truth"] and bank_hash == custody["lkf_ta_val"],
            "LKF custody mismatch",
        )
    decisions, originals, cache = core.audit_seals(ctx, backend)
    require(
        {k: originals[k] for k in ledger["seals_summary"]["b5_seals"]} == ledger["seals_summary"]["b5_seals"],
        "B5 decisions changed since pre-release ledger",
    )
    histories = read(ctx.path("histories_file"))["histories"]
    cal = sorted((h for h in histories if h["split"] == "calibration"), key=lambda h: h["id"])
    keys = [(h["id"], wi, a, h["search_seeds"][0]) for wi in range(20) for h in cal for a in ctx.adapter.actions]
    train_hash = digest(keys)
    require(
        len(keys) == 1200 and not set(ctx.histories).intersection(h["id"] for h in cal),
        "Training history overlap",
    )
    for (_, label, _, _), row in decisions.items():
        if label.startswith("B5"):
            diag = row["decision"]["diagnostics"]
            require(
                diag["offline_training_runs"] == 1200 and diag["offline_training_runs_sha256"] == train_hash,
                "Training ledger mismatch",
            )
    require(len(originals) == 42 and len(decisions) == 6192, "Incomplete original decisions")
    policy = frozen["budget_and_confirmation_policy"]
    main = [
        (b, t, m, extra)
        for b, t, m in product(
            policy["budget_order"],
            policy["noise_tracks"],
            frozen["methods"]["incremental_suite"],
        )
    ]
    registered = ledger["seals_summary"]["v4_seals_sha256"]
    hashes, cells = {}, {}
    for folder, suite in [
        (ref / (scene + "_ta_val_v4_search") / "seals_v4" / scene, main),
        (
            ref / "v4_campaign/seals_v4_campaign" / scene,
            list(_supplement(root, cfg, scene)),
        ),
    ]:
        expected = set()
        for b, tag, method, more in suite:
            key = f"B{b}/{tag}/{method['label']}"
            path = folder / (key + ".seal.json")
            expected.add(path)
            doc = core.checked(read(path), "seal_sha256")
            checks = dict(
                scene=scene,
                budget=b,
                tag=tag,
                method=method,
                registration_sha256=backend.binding,
                freeze_sha256=cfg["expected_freeze_sha256"],
                **more,
                **AUDIT,
            )
            require(
                all(doc[k] == v for k, v in checks.items()) and key not in hashes,
                f"Seal registration mismatch {key}",
            )
            if suite is main:
                require(doc["seal_sha256"] == registered[key], f"Ledger mismatch {key}")
            rows = doc["decisions"]
            require(
                len(rows) == 24 and {r["history_id"] for r in rows} == set(ctx.histories),
                "Incomplete history panel",
            )
            for row in rows:
                _audit_row(
                    row,
                    backend.tasks[tag, row["history_id"]],
                    b,
                    method,
                    backend,
                    tag,
                    cells,
                )
            hashes[path.relative_to(ref).as_posix()] = sha(path)
        require(expected == set(folder.rglob("*.seal.json")), "Unexpected V4 seals")
    return dict(
        baseline=originals,
        incremental=hashes,
        cache=cache,
        truth=truth_hash,
        bank=bank_hash,
        checkpoint=checkpoint,
        training_keys=train_hash,
        preset=digest(ctx.preset),
        paid_cells=len(cells),
    )


def _portable(command, data):
    if command == "load":
        data = dict(data, path=Path(data["path"]).name)
    return dict(command=command, **data)


def _requests(ctx, backend, counts):
    yield {"command": "audit"}
    for hid in ctx.histories:
        task, cells, available = core.proxy_design(ctx, backend, hid, counts)
        for k in counts:
            for command, data in core.proxy_requests(ctx, task, cells, available[:k]):
                yield _portable(command, data)


def _export(folder, scene, ctx, requests):
    folder.mkdir(parents=True, exist_ok=True)
    ckpt = ctx.path("b5_checkpoint")
    shutil.copyfile(ckpt, folder / ckpt.name)
    worker = Path(core.deep_ens.__file__).with_name("deep_ens_worker.py")
    shutil.copyfile(worker, folder / worker.name)
    path = folder / (scene + ".jsonl")
    path.write_text(
        "".join(json.dumps(req, allow_nan=False) + "\n" for req in requests),
        encoding="ascii",
    )


def command(args, cfg):
    root, ref, out = args.workspace.resolve(), args.reference, args.out
    require(
        args.stage in ("plan", "collect", "evaluate", "verify", "report")
        and out
        and (ref or args.stage in ("plan", "report"))
        and not any(
            (
                args.initializer,
                args.policy,
                args.assessment,
                args.config,
                args.frozen_workspace,
                args.workers,
                args.dispatch_config,
            )
        ),
        "Use --out and --reference, without overrides",
    )
    require(
        set(cfg["scenes"]) == {"lkf", "bund"} and cfg["proxy_sample_counts"] == [0, 8, 16, 24],
        "Incomplete holdout registration",
    )
    frozen = blind._freeze(root, cfg)
    alignment = report.validate_freeze_alignment(root)
    if args.stage == "report":
        return readback(root, out, frozen)
    if args.stage == "plan":
        return dict(
            alignment=alignment,
            scenes=list(cfg["scenes"]),
            native_runs=0,
            bootstrap=10000,
        )
    with exclusive(out):
        audits, contexts = {}, {}
        for scene in sorted(cfg["scenes"]):
            ctx, backend = contexts[scene] = _context(root, scene)
            with exclusive(ctx.out):
                audit = _audit(root, ref, cfg, scene, frozen, ctx, backend)
                requests = list(_requests(ctx, backend, cfg["proxy_sample_counts"]))
            audit["requests"] = digest(requests)
            audits[scene] = audit
            if args.stage == "collect":
                _export(out / "inputs", scene, ctx, requests)
            worker = Path(core.deep_ens.__file__).with_name("deep_ens_worker.py")
            ckpt = ctx.path("b5_checkpoint")
            inputs = {
                worker.name: sha(worker),
                ckpt.name: sha(ckpt),
                scene + ".jsonl": sha(out / "inputs" / (scene + ".jsonl")),
            }
            for name, expected in inputs.items():
                require(sha(out / "inputs" / name) == expected, "Changed worker, requests or checkpoint")
            freeze(out / (scene + "_inputs.json"), inputs)
        freeze(out / "audit.json", audits)
        if args.stage == "collect":
            return {
                s: dict(
                    original=len(a["baseline"]),
                    incremental=len(a["incremental"]),
                    paid_cells=a["paid_cells"],
                )
                for s, a in audits.items()
            }
        return _evaluate(root, out, ref, cfg, contexts, audits, frozen, args.stage)


class OfflineReplies:
    """Match each original worker call to the identical request executed on Windows."""

    def __init__(self, out, scene, audit):
        folder = out / "inputs"
        for name, expected in read(out / (scene + "_inputs.json")).items():
            require(sha(folder / name) == expected, f"Changed inference input {name}")
        req = [json.loads(s) for s in (folder / (scene + ".jsonl")).read_bytes().splitlines()]
        path = out / (scene + ".replies")
        replies = [json.loads(s) for s in path.read_bytes().splitlines()]
        require(
            digest(req) == audit["requests"]
            and len(req) == len(replies)
            and all(set(r) == {"ok"} for r in replies),
            "Incomplete inference transcript",
        )
        self.calls = iter(zip(req, replies, strict=True))
        runtime = self.request("audit")
        require(
            runtime["interpreter"].replace("\\", "/").lower() == core.deep_ens.DEFAULT_ALPHAPOSE.lower()
            and runtime["members"] == 5,
            "Unexpected Alphapose interpreter",
        )
        self.evidence = dict(
            runtime=runtime,
            replies_sha256=sha(path),
            requests_sha256=digest(req),
            checkpoint_sha256=audit["checkpoint"],
            count=len(replies),
        )

    def request(self, command, **data):
        request, reply = next(self.calls)
        require(digest(request) == digest(_portable(command, data)), "Changed proxy request")
        if command == "predict":
            require(
                sum(map(len, reply["ok"]["mean"])) == len(data["features"]),
                "Incomplete proxy prediction",
            )
        return reply["ok"]

    def __enter__(self):
        return self

    def __exit__(self, exc, *_):
        if exc is None:
            require(next(self.calls, None) is None, "Extra inference predictions")


def _panel(orders, spec, tax, rule):
    from .open_scene_metrics_v3 import Pair, pair_panel, soft_metrics

    menu = {f"{f}/{r['metric']}" for r in spec["facility_registry"] for f in r["facilities"]}
    require(
        len(menu) == spec["expected_monitor_count"] and len(orders) == 5,
        "Wrong holdout panel",
    )
    soft = soft_metrics(menu, spec, tax)
    pairs = pair_panel(orders, spec, soft)
    flags = [report.project_pair(p, rule).feasible for p in pairs.values()]
    opportunity = True if any(flags) else (None if None in flags else False)
    base = next(iter(pairs.values())).baseline
    pairs["u0"] = Pair.compare(base, base, 0, soft, spec["epsilon_loss"])
    return {k: (p, report.project_pair(p, rule)) for k, p in pairs.items()}, opportunity


def _score(hid, row, features, delivery, panel):
    from ..experiments.stage25_selection import _action

    action, triggered = _action(row["decision"], features, delivery)
    pairs, opportunity = panel
    pair, v = pairs[action]
    acted = action != "u0"
    return action, report.DecisionRecord(
        instance_id=hid,
        acted=acted,
        has_opportunity=opportunity,
        feasible=acted and v.feasible,
        grade=v.grade if acted else "-",
        hard_violated=v.hard_violated,
        any_violated=v.any_violated,
        degraded_vs_baseline=acted and v.degraded_vs_baseline,
        legacy_harm=acted and v.legacy_harm,
        max_exceedance_ratio=v.max_exceedance_ratio,
        baseline_cost=pair.baseline.cost,
        actual_cost=pair.action.cost,
        queries_used=row["queries_used"],
        conditional_triggered=triggered,
    )


def _truth(ctx, tasks, spec, audit):
    from ..analysis.track_a_projection import project_order

    vault = ctx.path("truth_archive")
    doc = read(vault / "truth_evaluation.json")
    require(sha(vault / "truth_evaluation.json") == audit["truth"], "Changed truth index")
    menu = {f"{f}/{r['metric']}" for r in spec["facility_registry"] for f in r["facilities"]}
    require(
        menu == {"/".join(x) for x in ctx.driver.expected_facilities(ctx)},
        "Changed facility registry",
    )
    data, oracles = {}, {}
    for hid, h in ctx.histories.items():
        state = ctx.driver.hidden_truth_state(h, ctx.protocol)
        require(
            digest(state) == doc["results"][hid]["truth_state_sha256"],
            "Truth draw mismatch",
        )
        orders, paired = [], {}
        for oi, seed in enumerate(h["final_evaluation_seeds"]):
            name = f"truth_scores/{hid}/o{oi}.json"
            raw = core.checked(read(vault / name), "order_sha256")
            require(
                sha(vault / name) == doc["files"][name]
                and raw["seed"] == seed
                and raw["truth_state_sha256"] == digest(state),
                "Order mismatch",
            )
            orders.append(project_order(raw, menu, set(spec["actions"]), hid))
            paired[seed] = {a: core.outcome(raw, a) for a in spec["actions"]}
        data[hid] = state, orders
        oracles[hid] = dict(
            decision=core.plain(
                core.methods.omniscient_oracle(
                    tasks["n15", hid],
                    paired,
                    expected_evaluation_seeds=h["final_evaluation_seeds"],
                )
            ),
            queries_used=0,
        )
    return data, oracles


def _groups(ctx, ref, audit, oracles):
    for key, expected in audit["baseline"].items():
        tag, label = key.split("/")
        path = core.seal_path(ctx.out, tag, label)
        require(sha(path) == expected, "Original seal changed")
        rows = core.checked(read(path), "seal_sha256")["decisions"]
        for b in ctx.budgets:
            yield (
                tag,
                b,
                label,
                {r["history_id"]: r for r in rows if r["budget"] in (0, b)},
            )
    for path, expected in audit["incremental"].items():
        require(sha(ref / path) == expected, "Incremental seal changed")
        doc = core.checked(read(ref / path), "seal_sha256")
        yield (
            doc["tag"],
            doc["budget"],
            doc["method"]["label"],
            {r["history_id"]: r for r in doc["decisions"]},
        )
    for tag, b in product(ctx.tracks, ctx.budgets):
        yield tag, b, "Oracle", oracles


def _tables(root, ref, scene, ctx, backend, frozen, audit):
    from dataclasses import asdict
    from .open_scene_metrics_v3 import Rule

    contract = report.load_contract(root)
    spec, system = frozen["scenes"][scene], frozen["evaluation_system"]
    data, oracles = _truth(ctx, backend.tasks, spec, audit)
    groups = list(_groups(ctx, ref, audit, oracles))
    require(
        len(groups) == len(set(g[:3] for g in groups)) == 308 + len(audit["incremental"]),
        "Incomplete evaluation groups",
    )
    for tax, mode in product(("Tax-S", "Tax-H"), system["modes"]):
        rule = Rule(**system["modes"][mode])
        panels = {hid: _panel(orders, spec, tax, rule) for hid, (_, orders) in data.items()}
        for tag, budget, label, rows in groups:
            require(rows.keys() == data.keys(), "Changed history set")
            for delivery in system["delivery_modes"]:
                fields = dict(
                    scene=scene,
                    track=tag,
                    budget=budget,
                    taxonomy=tax,
                    mode=mode,
                    delivery=delivery,
                    method=report.method_display_name(label, lang="en", contract=contract),
                    ranked=label != "Oracle",
                )
                scored = [_score(h, rows[h], data[h][0], delivery, panels[h]) for h in sorted(data)]
                summary = report.summarize_decisions([r for _, r in scored])
                yield (
                    fields,
                    {
                        k: v
                        for name, group in summary.items()
                        if name != "legacy_audit_only"
                        for k, v in group.items()
                    },
                    [dict(action=a, **asdict(r)) for a, r in scored],
                )


def _report(root, out, ref, cfg, contexts, audits, frozen, releases, workers):
    import csv
    import gzip
    from contextlib import ExitStack
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=out) as temp, ExitStack() as stack:
        writers, counts = {}, {}
        for scene, (ctx, backend) in contexts.items():
            for fields, metrics, detail in _tables(root, ref, scene, ctx, backend, frozen, audits[scene]):
                for name, rows in (
                    ("summary.csv", [metrics]),
                    ("decisions.csv.gz", detail),
                ):
                    if name not in writers:
                        path = Path(temp) / name
                        stream = stack.enter_context(
                            gzip.open(path, "wt", encoding="utf8", newline="")
                            if name.endswith(".gz")
                            else path.open("w", encoding="utf-8-sig", newline="")
                        )
                        writers[name] = csv.DictWriter(stream, [*fields, *rows[0]])
                        writers[name].writeheader()
                        counts[name] = 0
                    writers[name].writerows({**fields, **r} for r in rows)
                    counts[name] += len(rows)
        stack.close()
        for name in writers:
            path = Path(temp) / name
            if name.endswith(".gz"):
                raw = gzip.decompress(path.read_bytes())
                path.write_bytes(gzip.compress(raw, mtime=0))
            require(
                not (out / name).exists() or sha(out / name) == sha(path),
                "Changed report on retry",
            )
            path.replace(out / name)
    return dict(
        releases=releases,
        proxy=workers,
        rows=counts,
        files={k: sha(out / k) for k in counts},
        freeze_sha256=cfg["expected_freeze_sha256"],
        contract_sha256=sha(root / report.CONTRACT_RELPATH),
        audit_sha256=sha(out / "audit.json"),
        config=cfg,
        native_runs=0,
    )


def _evaluate(root, out, ref, cfg, contexts, audits, frozen, stage):
    workers = {s: OfflineReplies(out, s, a) for s, a in audits.items()}
    releases = {}
    for scene, (ctx, backend) in contexts.items():
        dest = ctx.root / "native_banks" / ctx.preset["id"]
        path = dest / "release.json"
        with exclusive(dest):
            if not path.exists():
                require(stage == "evaluate", "Missing release")
                core.release(replace(ctx, out=dest), backend.tasks, proxy_worker=workers[scene])
            doc = core.checked(read(path), "release_sha256")
            prov, audit = doc["provenance"], audits[scene]
            for key, source in [
                ("seals", "baseline"),
                ("cache_sha256", "cache"),
                ("truth_sha256", "truth"),
                ("validation_sha256", "bank"),
                ("b5_sha256", "checkpoint"),
                ("preset_sha256", "preset"),
            ]:
                require(prov[key] == audit[source], f"Release mismatch {key}")
            require(
                len(doc["labels"]) == 24
                and doc["bootstrap_resamples"] == 10000
                and set(doc["proxy_fidelity"]["metrics"]["Pretrained-DeepEns"]) == {"0", "8", "16", "24"},
                "Incomplete Gate 5 result",
            )
            releases[scene] = sha(path)
    manifest_path = out / "manifest.json"
    if stage == "evaluate":
        result = _report(
            root,
            out,
            ref,
            cfg,
            contexts,
            audits,
            frozen,
            releases,
            {s: w.evidence for s, w in workers.items()},
        )
        freeze(manifest_path, result)
    manifest = read(manifest_path)
    require(
        manifest["releases"] == releases
        and manifest["audit_sha256"] == sha(out / "audit.json")
        and manifest["contract_sha256"] == sha(root / report.CONTRACT_RELPATH)
        and manifest["proxy"] == {s: w.evidence for s, w in workers.items()}
        and all(sha(out / k) == h for k, h in manifest["files"].items()),
        "Release verification failed",
    )
    return dict(
        status="verified",
        releases=releases,
        rows=manifest["rows"],
        manifest=sha(manifest_path),
    )


def readback(root, out, frozen):
    """Recompute every reported metric from downloaded rows and pair histories within scenes."""
    import csv
    import gzip
    from itertools import islice
    from math import isclose
    from .paper_b_reporting import DecisionRecord
    from ..analysis.tango_paired import mcnemar_exact_p

    contract = report.load_contract(root)
    manifest = read(out / "manifest.json")
    require(
        manifest["contract_sha256"] == sha(root / report.CONTRACT_RELPATH)
        and manifest["audit_sha256"] == sha(out / "audit.json")
        and manifest["freeze_sha256"] == sha(root / report.FREEZE_RELPATH)
        and all(sha(out / k) == v for k, v in manifest["files"].items()),
        "Archive digest mismatch",
    )
    for scene, h in manifest["releases"].items():
        path = out / f"{scene}_ta_gate5/release.json"
        require(sha(path) == h, "Changed native release")
        core.checked(read(path), "release_sha256")
    primary = report.method_display_name(frozen["methods"]["primary"]["label"], lang="en", contract=contract)
    system = frozen["evaluation_system"]
    groups, compared, seen = {}, [], set()
    with (
        (out / "summary.csv").open(encoding="utf-8-sig") as summary,
        gzip.open(out / "decisions.csv.gz", "rt", encoding="utf8") as detail,
    ):
        records = csv.DictReader(detail)
        for row in csv.DictReader(summary):
            fields = (
                "scene",
                "track",
                "budget",
                "taxonomy",
                "mode",
                "delivery",
                "method",
                "ranked",
            )
            key = tuple(row[k] for k in fields)
            require(key not in seen, "Repeated group")
            seen.add(key)
            panel = {}
            for r in islice(records, 24):
                require(all(r[k] == row[k] for k in fields), "Misaligned history")
                data = {
                    k: r[k]
                    if k in ("instance_id", "grade")
                    else None
                    if r[k] == ""
                    else r[k] == "True"
                    if r[k] in ("True", "False")
                    else float(r[k])
                    for k in DecisionRecord.__dataclass_fields__
                }
                rec = DecisionRecord(**data)
                require(
                    rec.acted == (r["action"] != "u0") and rec.queries_used <= int(row["budget"]),
                    "Action or budget mismatch",
                )
                panel[rec.instance_id] = rec
            require(len(panel) == 24, "Repeated or missing history")
            for name, obj in report.summarize_decisions(list(panel.values())).items():
                if name == "legacy_audit_only":
                    continue
                for k, v in obj.items():
                    require(
                        row[k] == "" if v is None else isclose(float(row[k]), v, abs_tol=1e-11),
                        f"Summary mismatch {key} {k}",
                    )
            if (key[3], key[4], key[5], key[7]) == (
                system["primary_taxonomy"],
                system["primary_mode"],
                system["primary_delivery"],
                "True",
            ):
                groups.setdefault(key[:3], {})[row["method"]] = panel
        require(
            next(records, None) is None
            and len(seen) == manifest["rows"]["summary.csv"]
            and len(seen) * 24 == manifest["rows"]["decisions.csv.gz"],
            "Extra or missing rows",
        )
    require(len(groups) == 28, "Incomplete primary panels")
    for (scene, track, budget), methods in groups.items():
        for other, right in methods.items():
            if other == primary:
                continue
            left = methods[primary]
            require(
                left.keys() == right.keys()
                and all(left[h].has_opportunity == right[h].has_opportunity for h in left),
                "Unpaired histories",
            )
            for k in (
                "feasible",
                "degraded_vs_baseline",
                "hard_violated",
                "any_violated",
            ):
                pairs = [(getattr(left[h], k), getattr(right[h], k)) for h in left]
                pairs = [pair for pair in pairs if None not in pair]
                a, b = pairs.count((True, False)), pairs.count((False, True))
                compared.append(
                    dict(
                        scene=scene,
                        track=track,
                        budget=budget,
                        primary=primary,
                        comparator=other,
                        outcome=k,
                        paired_n=len(pairs),
                        primary_only=a,
                        comparator_only=b,
                        mcnemar_p_two_sided=mcnemar_exact_p(a, b) if pairs else None,
                    )
                )
    with (out / "paired.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, list(compared[0]))
        writer.writeheader()
        writer.writerows(compared)
    return dict(
        verified=manifest["rows"],
        comparisons=len(compared),
        paired_sha256=sha(out / "paired.csv"),
    )
