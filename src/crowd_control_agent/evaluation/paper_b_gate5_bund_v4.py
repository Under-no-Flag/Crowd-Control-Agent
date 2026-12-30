"""Prospective Bund v4 Gate 5. Only evaluate may open held-out outcomes."""

from __future__ import annotations

import csv
import gzip
import io
from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from itertools import islice, product
from pathlib import Path
from statistics import fmean

from ..analysis.tango_paired import mcnemar_exact_p
from ..analysis.track_a_projection import checked_file
from ..analysis.waterfront_v2_diagnostics import _coverage
from ..experiments import track_a_v4_blind_bund_v4 as blind
from ..experiments.track_a_v4_blind import _freeze
from ..experiments.qualification_replay import require
from ..experiments.stage25_selection import AUDIT, CONDITIONAL
from ..experiments.track_a import bund_v4 as bund, phase3_core as core
from ..provenance import digest, exclusive, freeze, read, sha
from . import paper_b_gate5 as gate, paper_b_reporting as report
from .open_scene_metrics_v3 import Rule

BENCHMARK = "paper_b_gate5_bund_v4"
SCENE = "bund_v4"
RELEASE = "bund_v4_ta_gate5"
# Pin the canonical JSON including archive paths, ledger digest and all protocol bindings.
PRESET_DIGEST = "5896e770adcefc8cfd7602c37e920985e94a618942f9dc6dd5beaf68f5ea7d2d"
BASE = (
    "u0", "B1", "B2", "B3", "B4", "B5", "B5+Cert", "B6", "B7", "Ours-v3-hier",
    "Ours-v2.2", "Ours-v3", "Ours-v3-hier-noLowRank", "Ours-v3-hier-linear",
)
V4 = ("B3-Mitig", "B4-Mitig", "A5o", "A4a")
V5 = ("V5", "V5a")
RANKED = BASE + V4 + V5
LABELS = RANKED + ("Oracle",)
TRACKS = ("n00", "n15")
TAXONOMIES = ("Tax-S", "Tax-H")
OUTCOMES = ("feasible", "degraded_vs_baseline", "hard_violated", "any_violated")
FILES = (f"{RELEASE}/release.json", "audit.json", "truth_panel_audit.json",
         "summary.csv", "decisions.csv.gz", "paired.csv")
ROWS = {"summary.csv": 3528, "decisions.csv.gz": 84672, "paired.csv": 2128}


def _names(contract):
    names = {k: report.method_display_name("V4-OneShot" if k == "A5o" else k,
                                           lang="en", contract=contract) for k in LABELS}
    # Expand the contract abbreviation for the fixed radius in frozen physres_v4.
    names["A4a"] = names["A4a"].replace("(Fixed-R)", "(Fixed Radius r=2.0)")
    require(len(set(names.values())) == len(LABELS), "Method display name collision")
    return names


def _spec(frozen, addendum, adapter):
    spec = {**frozen["scenes"]["bund"], **addendum["monitors_and_actions"],
            "scene_id": addendum["scene_id"]}
    require(tuple(spec["actions"]) == adapter.actions == bund.ACTIONS_V4
            and spec["hurdles"] == {a: adapter.hurdles[a] for a in adapter.actions[1:]},
            "Bund v4 action or hurdle mismatch")
    return spec


def _check(path, expected):
    require(path.is_file() and sha(path) == expected, f"SHA-256 mismatch at {path}")


def _registration(root, cfg):
    require(digest(cfg) == PRESET_DIGEST, "Changed Gate 5 preset or expected hashes")
    for key, expected in cfg["input_sha256"].items():
        _check(root / cfg[key], expected)
    for key, field in (("ledger", "expected_ledger_sha256"), ("contract", "expected_contract_sha256"),
                       ("freeze_v1_config", "expected_freeze_v1_sha256"),
                       ("v5_freeze_config", "expected_v5_freeze_sha256"), ("model", "model_sha256")):
        _check(root / cfg[key], cfg[field])
    frozen = _freeze(root, cfg)
    addendum = blind._addendum(root, cfg, frozen)
    try:
        alignment = report.validate_v5_freeze_alignment(root)
    except AssertionError as exc:
        raise ValueError(f"Freeze alignment failed: {exc}") from exc
    require(alignment["upstream_v4_sha256"] == cfg["expected_freeze_sha256"]
            and alignment["upstream_v4"]["freeze_sources_verified"] == 8
            and alignment["v5_sources_verified"] == 4, "Incomplete freeze chain")
    ledger = read(root / cfg["ledger"])
    anchors = ledger["anchors"]
    require(ledger["scene_id"] == cfg["scene_id"] == bund.TRACK_A_V4
            and ledger["scene"] == SCENE and not any(ledger["holdout_blind_attestation"].values())
            and anchors["model_sha256"] == cfg["model_sha256"] == addendum["model_sha256"] == bund.MODEL_SHA
            and anchors["freeze_v1_sha256"] == core.EXPECTED
            and anchors["freeze_v2_sha256"] == alignment["upstream_v4_sha256"]
            and anchors["v5_freeze_sha256"] == alignment["v5_freeze_sha256"]
            and anchors["addendum_sha256"] == cfg["expected_addendum_sha256"]
            and anchors["calibrated_radius"] == addendum["calibrated_radius"], "Ledger binding mismatch")
    for stage, labels in (("stage5a_v4", V4), ("stage5b_v5", V5)):
        require(set(ledger[stage]["seals"]) == {
            f"B{b}/{t}/{k}" for b, t, k in product(core.BUDGETS, TRACKS, labels)
        }, f"Incomplete ledger for {stage}")
    require(set(ledger["stage4b_b5"]["seals_sha256"]) == {
        f"{t}/{k}.seal.json" for t, k in product(TRACKS, ("B5", "B5+Cert"))
    }, "Incomplete B5 ledger")
    spec = _spec(frozen, addendum, bund.BundV4SceneAdapter(root))
    return frozen, ledger, spec, alignment


@dataclass(frozen=True)
class _SearchView:
    """Route core.release's writable experiment lock to the release directory.

    The synced cache has a binding hash in cache_registration.json. Its identical
    model_binding.json is stored with the banks and verified before release.
    """
    source: Path
    binding: Path
    lock_dir: Path

    def mkdir(self, **kwargs):
        self.lock_dir.mkdir(**kwargs)

    def __truediv__(self, name):
        if name == "experiment.lock":
            return self.lock_dir / name
        if name == "model_binding.json":
            return self.binding
        require(name in ("cache", "seals", "cache_registration.json", "online_cache_summary.json",
                         "b5_summary.json"), f"Unexpected search access {name}")
        return self.source / name


@dataclass
class _Stage(core.Stage):
    search_view: _SearchView | None = None

    def path(self, key):
        if key == "search_archive" and self.search_view is not None:
            return self.search_view
        return super().path(key)


def _context(root, cfg):
    # Stage.suite and audit_seals use the original V1 benchmark registration.
    preset = dict(cfg, id=RELEASE, freeze_config=cfg["freeze_v1_config"],
                  expected_freeze_sha256=cfg["expected_freeze_v1_sha256"])
    scene, protocol, doc = (read(root / cfg[k]) for k in ("scene_config", "protocol", "histories_file"))
    rows = bund.common.validate_and_enroll(doc, protocol, active_splits=("validation",))["splits"]["validation"]
    ctx = _Stage(root, root / cfg["search_archive"], preset, scene, protocol, {r["id"]: r for r in rows},
                 {}, {}, 1, 1, bund.BundV4SceneAdapter(root), bund.driver())
    tasks = ctx.tasks(ctx.path("val_bank_archive"))
    require(ctx.budgets == core.BUDGETS and ctx.tracks == {"n00": 0., "n15": .15}
            and len(ctx.histories) == 24 and set(tasks) == set(product(TRACKS, ctx.histories))
            and {s[0] for s in ctx.suite()} == set(BASE), "Incomplete Gate 5 registration")
    return ctx, core.CacheOnlyBackend(ctx, tasks)


def _custody(ctx, backend, anchors):
    models = ctx.path("cal_models_archive")
    files = {
        "p1": ctx.path("prefix_archive") / "prefix_calibration.json",
        "cal_index": ctx.path("cal_archive") / "track_a_evaluation.json",
        "gate_c": ctx.path("gate_c"),
        "b1_calibration": models / "b1_calibration.json",
        "b5_checkpoint": ctx.path("b5_checkpoint"),
        "val_index": ctx.path("val_bank_archive") / "track_a_evaluation.json",
        "truth_index": ctx.path("truth_archive") / "truth_evaluation.json",
        "online_cache_summary": ctx.out / "online_cache_summary.json",
        "b5_summary": ctx.out / "b5_summary.json",
    }
    for key, path in files.items():
        _check(path, anchors[key + "_sha256"])
    bund.require_gate_c(ctx.root / "native_banks", ctx.root)
    binding = backend.registration["model_binding_sha256"]
    require(binding == ctx.preset["expected_model_binding_sha256"], "Wrong model registration")
    for key in ("prefix_archive", "cal_archive", "val_bank_archive", "truth_archive"):
        _check(ctx.path(key) / "model_binding.json", binding)
    if (ctx.out / "model_binding.json").exists():
        _check(ctx.out / "model_binding.json", binding)
    model = read(ctx.path("val_bank_archive") / "model_binding.json")
    require(model["driver_sha256"] == sha(bund.__file__)
            and model["population_sha256"] == sha(bund.real_v4.__file__)
            and model["model_sha256"] == bund.MODEL_SHA, "Changed Bund driver or model")


def _training(ctx, decisions, anchors):
    histories = read(ctx.path("histories_file"))["histories"]
    cal = sorted((h for h in histories if h["split"] == "calibration"), key=lambda h: h["id"])
    ids = {h["id"] for h in cal}
    keys = [(h["id"], wi, a, h["search_seeds"][0]) for wi in range(20) for h in cal for a in ctx.adapter.actions]
    expected = digest(keys)
    receipt = read(ctx.path("cal_models_archive") / "b5_training_receipt.json")
    require(len(ids) == 10 and ids.isdisjoint(ctx.histories) and receipt["split"] == "calibration"
            and set(receipt["calibration_histories"]) == ids
            and receipt["training_runs"] == len(set(keys)) == 1200
            and receipt["training_runs_sha256"] == expected
            and receipt["bank_sha256"] == anchors["cal_index_sha256"]
            and receipt["checkpoint_sha256"] == anchors["b5_checkpoint_sha256"], "B5 training mismatch")
    for (_, label, _, _), row in decisions.items():
        if label.startswith("B5"):
            diag = row["decision"]["diagnostics"]
            require(diag["offline_training_runs"] == 1200 and diag["offline_training_runs_sha256"] == expected,
                    "B5 decision training keys changed")
    return expected


def _audit_row(row, task, budget, method, backend, tag, cells):
    # The shared check accepts the initial search order plus confirm_orders.
    if method["label"] in V5:
        require(method["reserved_confirm_orders"] == 2, "Changed V5 reservation")
        method = dict(method, confirm_orders=2)
    gate._audit_row(row, task, budget, method, backend, tag, cells)


def _audit(ref, cfg, frozen, ledger, ctx, backend):
    anchors = ledger["anchors"]
    _custody(ctx, backend, anchors)
    decisions, originals, cache = core.audit_seals(ctx, backend)
    require(len(originals) == 28 and len(decisions) == 3840, "Incomplete baseline seals")
    require({k + ".seal.json": v for k, v in originals.items() if k.split("/")[1].startswith("B5")}
            == ledger["stage4b_b5"]["seals_sha256"], "B5 ledger mismatch")
    training = _training(ctx, decisions, anchors)
    v5_id = read(ctx.root / cfg["v5_freeze_config"])["method_id"]
    suites = {
        "stage5a_v4": frozen["methods"]["incremental_suite"],
        "stage5b_v5": [dict(label=k, method_id=v5_id, variant=k, reserved_confirm_orders=2) for k in V5],
    }
    cells, hashes, counts = {}, {}, {"baseline": len(decisions)}
    for stage, suite in suites.items():
        v5 = stage == "stage5b_v5"
        folder = ref / cfg["v5_seals" if v5 else "v4_seals"]
        registered = ledger[stage]["seals"]
        require(set(folder.rglob("*.seal.json")) == {folder / (k + ".seal.json") for k in registered},
                f"Unexpected seal inventory for {stage}")
        counts[stage] = 0
        for b, tag, method in product(ctx.budgets, ctx.tracks, suite):
            key = f"B{b}/{tag}/{method['label']}"
            path = folder / (key + ".seal.json")
            doc = core.checked(read(path), "seal_sha256")
            checks = dict(scene=SCENE, budget=b, tag=tag, method=method, registration_sha256=backend.binding,
                          freeze_sha256=anchors["freeze_v2_sha256"], addendum_sha256=anchors["addendum_sha256"],
                          seal_sha256=registered[key], **AUDIT)
            if v5:
                checks["v5_freeze_sha256"] = anchors["v5_freeze_sha256"]
            require(all(doc[k] == v for k, v in checks.items()), f"Seal registration mismatch {key}")
            rows = doc["decisions"]
            require(len(rows) == 24 and {r["history_id"] for r in rows} == ctx.histories.keys(),
                    f"Incomplete histories for {key}")
            for row in rows:
                task = backend.tasks[tag, row["history_id"]]
                _audit_row(row, task, b, method, backend, tag, cells)
            hashes[path.relative_to(ref).as_posix()] = sha(path)
            counts[stage] += len(rows)
    require(counts["stage5a_v4"] == 1344 and counts["stage5b_v5"] == 672, "Incomplete incremental decisions")
    return dict(baseline=originals, incremental=hashes, cache=cache, anchors=anchors, training_keys=training,
                truth=anchors["truth_index_sha256"], bank=anchors["val_index_sha256"],
                checkpoint=anchors["b5_checkpoint_sha256"], preset=digest(ctx.preset), paid_cells=len(cells),
                decisions=counts, histories=sorted(ctx.histories), ledger_sha256=cfg["expected_ledger_sha256"])


def _verify_release(doc, audit):
    core.checked(doc, "release_sha256")
    prov = doc["provenance"]
    for key, source in (("seals", "baseline"), ("cache_sha256", "cache"), ("truth_sha256", "truth"),
                        ("validation_sha256", "bank"), ("b5_sha256", "checkpoint"), ("preset_sha256", "preset")):
        require(prov[key] == audit[source], f"Release mismatch {key}")
    proxy = doc["proxy_fidelity"]
    b5 = proxy["metrics"]["Pretrained-DeepEns"]
    require(prov["freeze_sha256"] == core.EXPECTED and sorted(doc["labels"]) == audit["histories"]
            and len(doc["labels"]) == 24 and doc["primary_budget"] == 32
            and doc["bootstrap_resamples"] == 10000 and doc["bootstrap_seed"] == 20261215
            and set(b5) == {"0", "8", "16", "24"} and all(m["n_total"] == 24 * 32 * 6 for m in b5.values())
            and proxy["sample_indices"].keys() == doc["labels"].keys()
            and all(len(set(ids)) == len(ids) == 24 for ids in proxy["sample_indices"].values()),
            "Incomplete Gate 5 release")


def _release(ctx, backend, out, audit, proxy_worker=None):
    dest = out / RELEASE
    view = _SearchView(ctx.out, ctx.path("val_bank_archive") / "model_binding.json", dest)
    core.release(replace(ctx, out=dest, search_view=view), backend.tasks, proxy_worker=proxy_worker)
    _verify_release(read(dest / "release.json"), audit)


def _channel_summary(ctx, audit):
    vault = ctx.path("truth_archive")
    index = checked_file(vault / "truth_evaluation.json", audit["truth"])
    channels = defaultdict(list)
    branches = 0
    for hid, h in ctx.histories.items():
        for oi, seed in enumerate(h["final_evaluation_seeds"]):
            name = f"truth_scores/{hid}/o{oi}.json"
            order = checked_file(vault / name, index["files"][name])
            require(order["history_id"] == hid and order["seed"] == seed
                    and set(order["zone_metrics"]) == set(bund.ACTIONS_V4), "Changed channel panel")
            for action, row in order["zone_metrics"].items():
                branches += 1
                for ch in ("N", "S"):
                    channels[ch, action].append(row["channel_diagnostics"][ch])
    require(branches == 720, "Missing truth branches")
    result = {"branches": branches}
    for (ch, action), rows in sorted(channels.items()):
        require(len(rows) == 120, "Missing channel observations")
        metrics = {}
        for field in ("occupancy_1hz_summary.peak_people", "occupancy_1hz_summary.at_600s",
                      "density_summary.peak_density_p_m2", "crossing_time_s.p95", "crossing_time_s.max",
                      "flow_imbalance.max_rolling_60s_in_minus_out", "unfinished_at_horizon", "last_finish_s"):
            values = []
            for row in rows:
                value = row
                for key in field.split("."):
                    value = value[key]
                if value is not None:
                    values.append(value)
            metrics[field] = dict(n_known=len(values), mean=fmean(values) if values else None,
                                  maximum=max(values, default=None))
        result.setdefault(ch, {})[action] = dict(branches=len(rows), metrics=metrics)
    return result


def _truth_panel(panels, actions):
    histories = {}
    for hid, (pairs, opportunity) in panels.items():
        base = pairs["u0"][1]
        histories[hid] = dict(
            u0_hard=base.hard_violated, u0_any=base.any_violated, opportunity=opportunity,
            feasible_actions=[a for a in actions if pairs[a][1].feasible is True],
            unknown_actions=[a for a in actions if pairs[a][1].feasible is None],
        )
    rows = list(histories.values())
    best, coverage, gain = _coverage([set(r["feasible_actions"]) for r in rows])
    return dict(
        histories=histories, u0_hard=sum(r["u0_hard"] is True for r in rows),
        opportunity=sum(r["opportunity"] is True for r in rows),
        unknown_opportunity=sum(r["opportunity"] is None for r in rows),
        regime0=sum(r["u0_any"] is False and r["opportunity"] is False for r in rows),
        infeasible_all_actions=sum(r["u0_hard"] is True and r["opportunity"] is False for r in rows),
        per_action_feas_counts={a: sum(a in r["feasible_actions"] for r in rows) for a in actions},
        exclusive_opp_counts={a: sum(r["feasible_actions"] == [a] and not r["unknown_actions"]
                                     for r in rows) for a in actions},
        best_fixed_action=best, best_fixed_measure_coverage=coverage, switching_coverage_gain=gain,
    )


def _metrics(records):
    return {k: v for name, group in report.summarize_decisions(records).items()
            if name != "legacy_audit_only" for k, v in group.items()}


def _fields(names, track, budget, tax, mode, delivery, label):
    return dict(scene=SCENE, track=track, budget=budget, taxonomy=tax, mode=mode, delivery=delivery,
                internal_label=label, method=names[label], ranked=label != "Oracle")


def _tables(data, groups, spec, system, names, truth_audit):
    indexed = {}
    for tag, b, label, rows in groups:
        key = tag, b, label
        require(key not in indexed and rows.keys() == data.keys(), f"Duplicate group or changed histories {key}")
        indexed[key] = rows
    require(indexed.keys() == set(product(TRACKS, core.BUDGETS, LABELS)) and len(data) == 24,
            "Incomplete Gate 5 panels")
    for tax, mode in product(TAXONOMIES, system["modes"]):
        rule = Rule(**system["modes"][mode])
        panels = {h: gate._panel(orders, spec, tax, rule) for h, (_, orders) in data.items()}
        if mode == "M-Mitig":
            truth_audit[tax] = _truth_panel(panels, spec["actions"][1:])
        for tag, b, delivery, label in product(TRACKS, sorted(core.BUDGETS), system["delivery_modes"], LABELS):
            rows = indexed[tag, b, label]
            scored = [gate._score(h, rows[h], data[h][0], delivery, panels[h]) for h in sorted(data)]
            yield _fields(names, tag, b, tax, mode, delivery, label), scored


def _collect_panel(panels, fields, records):
    if fields["mode"] == "M-Mitig" and fields["delivery"] == CONDITIONAL and fields["ranked"]:
        key = fields["track"], fields["budget"], fields["taxonomy"]
        panels[key][fields["internal_label"]] = {r.instance_id: r for r in records}


def _paired(panels, names):
    require(panels.keys() == set(product(TRACKS, core.BUDGETS, TAXONOMIES)), "Missing McNemar panels")
    for (track, budget, tax), methods in sorted(panels.items()):
        require(methods.keys() == set(RANKED), "Incomplete ranked panel")
        left = methods["V5"]
        for label in RANKED:
            if label == "V5":
                continue
            right = methods[label]
            require(len(left) == 24 and left.keys() == right.keys()
                    and all(left[h].has_opportunity == right[h].has_opportunity for h in left),
                    "Unpaired histories")
            for outcome in OUTCOMES:
                pairs = [(getattr(left[h], outcome), getattr(right[h], outcome)) for h in left]
                pairs = [pair for pair in pairs if None not in pair]
                a, b = pairs.count((True, False)), pairs.count((False, True))
                yield dict(scene=SCENE, track=track, budget=budget, taxonomy=tax, mode="M-Mitig",
                           delivery=CONDITIONAL, primary_internal_label="V5", primary=names["V5"],
                           comparator_internal_label=label, comparator=names[label], outcome=outcome,
                           paired_n=len(pairs), primary_only=a, comparator_only=b,
                           mcnemar_p_two_sided=mcnemar_exact_p(a, b) if pairs else None)


def _writer(stream, fields):
    writer = csv.DictWriter(stream, list(fields))
    writer.writeheader()
    return writer


def _write_tables(out, tables, names):
    panels = defaultdict(dict)
    counts = dict.fromkeys(ROWS, 0)
    with (
        (out / "summary.csv").open("x", encoding="utf-8-sig", newline="") as summary,
        gzip.GzipFile(out / "decisions.csv.gz", "xb", mtime=0) as compressed,
        io.TextIOWrapper(compressed, encoding="utf8", newline="") as detail,
    ):
        for fields, scored in tables:
            records = [r for _, r in scored]
            metrics = _metrics(records)
            if not counts["summary.csv"]:
                totals = _writer(summary, [*fields, *metrics])
                instances = _writer(detail, [*fields, "action", *report.DecisionRecord.__dataclass_fields__])
            totals.writerow({**fields, **metrics})
            instances.writerows(dict(fields, action=a, **asdict(r)) for a, r in scored)
            counts["summary.csv"] += 1
            counts["decisions.csv.gz"] += len(records)
            _collect_panel(panels, fields, records)
    with (out / "paired.csv").open("x", encoding="utf-8-sig", newline="") as stream:
        for row in _paired(panels, names):
            if not counts["paired.csv"]:
                writer = _writer(stream, row)
            writer.writerow(row)
            counts["paired.csv"] += 1
    require(counts == ROWS, "Incomplete report")
    return counts


def _manifest(out, cfg, rows):
    return dict(benchmark=BENCHMARK, config=cfg, rows=rows, native_runs=0,
                freeze_v1_sha256=cfg["expected_freeze_v1_sha256"], freeze_sha256=cfg["expected_freeze_sha256"],
                v5_freeze_sha256=cfg["expected_v5_freeze_sha256"], contract_sha256=cfg["expected_contract_sha256"],
                addendum_sha256=cfg["expected_addendum_sha256"], ledger_sha256=cfg["expected_ledger_sha256"],
                files={name: sha(out / name) for name in FILES})


def _csv_row(row):
    return {key: "" if value is None else str(value) for key, value in row.items()}


def _record(row, fields):
    data = {}
    for key in report.DecisionRecord.__dataclass_fields__:
        value = row[key]
        if key in ("instance_id", "grade"):
            data[key] = value
        elif value == "":
            data[key] = None
        elif key == "queries_used":
            data[key] = int(value)
        elif key in ("max_exceedance_ratio", "baseline_cost", "actual_cost", "delay_increase_s",
                     "exposure_reduction_s"):
            data[key] = float(value)
        else:
            require(value in ("True", "False"), f"Invalid flag {key}")
            data[key] = value == "True"
    rec = report.DecisionRecord(**data)
    require(row["action"] in bund.ACTIONS_V4 and rec.acted == (row["action"] != "u0")
            and rec.queries_used is not None and 0 <= rec.queries_used <= fields["budget"]
            and all(row[k] == v for k, v in _csv_row(fields).items()), "Misaligned decision")
    return rec


def readback(out, cfg, system, names):
    """Read only the exported files. Rebuild every group and paired outcome from instance data."""
    manifest = read(out / "manifest.json")
    require(manifest == _manifest(out, cfg, ROWS), "Archive digest or registration mismatch")
    audit = read(out / "audit.json")
    _verify_release(read(out / FILES[0]), audit)
    panels = defaultdict(dict)
    counts = dict.fromkeys(ROWS, 0)
    with (
        (out / "summary.csv").open(encoding="utf-8-sig", newline="") as summary,
        gzip.open(out / "decisions.csv.gz", "rt", encoding="utf8", newline="") as detail,
    ):
        totals, instances = csv.DictReader(summary), csv.DictReader(detail)
        for tax, mode, tag, b, delivery, label in product(
            TAXONOMIES, system["modes"], TRACKS, sorted(core.BUDGETS), system["delivery_modes"], LABELS
        ):
            fields = _fields(names, tag, b, tax, mode, delivery, label)
            records = [_record(row, fields) for row in islice(instances, 24)]
            require([r.instance_id for r in records] == audit["histories"], "Missing or reordered histories")
            require(next(totals, None) == _csv_row({**fields, **_metrics(records)}), f"Summary mismatch {fields}")
            counts["summary.csv"] += 1
            counts["decisions.csv.gz"] += len(records)
            _collect_panel(panels, fields, records)
        require(next(totals, None) is None and next(instances, None) is None, "Unexpected report rows")
    with (out / "paired.csv").open(encoding="utf-8-sig", newline="") as stream:
        pairs = csv.DictReader(stream)
        for expected in _paired(panels, names):
            require(next(pairs, None) == _csv_row(expected), f"McNemar mismatch {expected}")
            counts["paired.csv"] += 1
        require(next(pairs, None) is None, "Unexpected comparisons")
    require(counts == manifest["rows"], "Manifest row count mismatch")
    return dict(status="verified", rows=counts, manifest=sha(out / "manifest.json"), native_runs=0)


def command(args, cfg, *, proxy_worker=None):
    root = args.workspace.resolve()
    require(args.stage in ("plan", "evaluate", "report") and args.out
            and (args.stage != "evaluate" or args.reference)
            and all(getattr(args, key, None) is None for key in (
                "config", "initializer", "assessment", "policy", "workers", "dispatch_config", "frozen_workspace"
            )), "Use plan, evaluate or report with --out and --reference, without overrides")
    out = args.out.resolve()
    ref = (getattr(args, "reference", None) or root / "out").resolve()
    require(not any(out.is_relative_to(path) for path in (ref, (root / "out").resolve(),
                                                          (root / "native_banks").resolve())),
            "Keep --out separate from the banks and reference directory")
    frozen, ledger, spec, alignment = _registration(root, cfg)
    names = _names(report.load_contract(root))
    system = frozen["evaluation_system"]
    if args.stage == "plan":
        return dict(benchmark=BENCHMARK, scene_id=cfg["scene_id"], alignment=alignment, histories=24,
                    ranked=len(RANKED), methods=names, actions=spec["actions"], hurdles=spec["hurdles"],
                    bootstrap=cfg["bootstrap_resamples"], expected_rows=ROWS, native_runs=0)
    if args.stage == "report":
        return readback(out, cfg, system, names)

    require(not out.exists() or not any(out.iterdir()), "Gate 5 requires an empty output directory")
    with exclusive(out):
        ctx, backend = _context(root, cfg)
        audit = _audit(ref, cfg, frozen, ledger, ctx, backend)
        freeze(out / "audit.json", audit)
        _release(ctx, backend, out, audit, proxy_worker)
        data, oracles = gate._truth(ctx, backend.tasks, spec, audit)
        truth = dict(scene_id=cfg["scene_id"], mode="M-Mitig", orders=5,
                     channel_diagnostics=_channel_summary(ctx, audit))
        groups = gate._groups(ctx, ref, audit, oracles)
        counts = _write_tables(out, _tables(data, groups, spec, system, names, truth), names)
        freeze(out / "truth_panel_audit.json", truth)
        freeze(out / "manifest.json", _manifest(out, cfg, counts))
    return readback(out, cfg, system, names)
