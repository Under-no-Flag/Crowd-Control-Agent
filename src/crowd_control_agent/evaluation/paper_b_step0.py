"""Read-only three-scene Step 0 evaluation and cache-only mechanism replay."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import csv
import multiprocessing
import os
from dataclasses import asdict, replace
from functools import cache
from itertools import product
import json
from math import comb

from . import paper_b_gate5 as gate, paper_b_reporting as report
from .open_scene_metrics_v3 import Rule
from .paper_b_v5_1_freeze import SOURCE as V51_SOURCE
from ..experiments import track_a_v4_blind as blind, track_a_v4_campaign as campaign
from ..experiments.stage25_selection import _HistoryMacro, AUDIT
from ..experiments.track_a import phase3_core as core
from ..experiments.qualification_replay import require
from ..methods.assessment.paper_b_v2 import physres_v5_1 as v51, v5_gate
from ..methods.assessment.paper_b_v2.physres_v5 import ACTIVE as V5_ACTIVE
from ..methods.assessment.paper_b_v2.step0_sandbox import Variant, replay
from ..config.registry import STEP0_PRESETS
from ..provenance import read, sha

SCENES = {"fzm": 24, "itw": 22, "lkf": 24}
TRACKS = ("n15", "n00")
BATCHES = [
    "paper_b_v4_batch_" + b
    for b in ("b_ablations", "a2_fixed_pairs", "a2_fixed_b32", "a1_budgets")
]


METRICS = (
    "intervention_recall_pct",
    "intervention_precision_pct",
    "false_intervention_rate_pct",
    "hard_violation_rate_pct",
    "any_violation_rate_pct",
    "baseline_degradation_rate_pct",
    "relative_cost_change_pct",
    "mean_sim_queries",
)


def panel_spec(frozen, scene, ctx):
    spec = dict(frozen["scenes"][scene])
    if scene in ("fzm", "itw"):
        # Development registries describe reporting areas, not native monitors.
        by_metric = defaultdict(list)
        for facility, metric in ctx.driver.expected_facilities(ctx):
            by_metric[metric].append(facility)
        for tax, field in (("S", "soft"), ("H", "hard_metrics")):
            registered = {
                r["metric"] for r in spec["facility_registry"] if r["tax_s"] == tax
            }
            require(registered == set(spec[field]), f"Changed {scene} {field}")
        require(
            by_metric.keys() == set(spec["soft"]) | set(spec["hard_metrics"]),
            f"Changed {scene} monitor metrics",
        )
        spec["facility_registry"] = [
            dict(metric=m, facilities=names) for m, names in by_metric.items()
        ]
        spec["expected_monitor_count"] = sum(map(len, by_metric.values()))
    return spec


def mcnemar(pairs):
    """Exact conditional two-sided binomial test. Drop unknown endpoints pairwise."""
    counts = Counter((a, b) for a, b in pairs if a is not None and b is not None)
    x, y = counts[True, False], counts[False, True]
    n = x + y
    return dict(
        paired=sum(counts.values()),
        method_only=x,
        reference_only=y,
        p_value=min(1.0, 2 * sum(comb(n, i) for i in range(min(x, y) + 1)) / 2**n)
        if counts
        else None,
    )


def metrics(records):
    raw = report.summarize_decisions(records)
    fields = {
        k: v
        for group, values in raw.items()
        if group != "legacy_audit_only"
        for k, v in values.items()
    }
    return {k: fields[k] for k in METRICS}


def schedule(root, scene, frozen):
    yield from gate._supplement(root, dict(campaigns=BATCHES), scene)
    if scene == "lkf":
        for b, t, m in product(
            core.BUDGETS, TRACKS, frozen["methods"]["incremental_suite"]
        ):
            yield b, t, m, {}


def load_groups(
    root,
    ref,
    scene,
    backend,
    frozen,
    freeze_hash,
    sandbox,
    skipped=None,
    *,
    dynamic=False,
    budgets=core.BUDGETS,
):
    if skipped is None:
        skipped = []
    groups = {}
    cells = {}
    ids = {h for t, h in backend.tasks}

    def index(rows):
        result = {r["history_id"]: r for r in rows}
        require(
            len(result) == len(rows) and result.keys() == ids,
            "Incomplete or duplicate history",
        )
        return result

    baseline_labels = set()
    if not sandbox:
        cfg = gate._preset(root, scene + "_ta_gate5")
        suite = replace(backend.ctx, preset=cfg).suite(plan=True)
        for t, (label, mid, _, _, budgets) in product(TRACKS, suite):
            baseline_labels.add(label)
            path = core.seal_path(backend.ctx.out, t, label)
            if label in ("B5", "B5+Cert"):
                try:
                    path.lstat()  # Broken links and unreadable files must still fail.
                except FileNotFoundError:
                    skipped.append(
                        dict(scene=scene, track=t, method=label, path=str(path))
                    )
                    continue
            doc = core.checked(read(path), "seal_sha256")
            require(
                doc["label"] == label
                and doc["method_id"] == mid
                and len(doc["decisions"]) == len(ids) * len(budgets)
                and all(
                    r["decision"]["method_id"] == mid and r["budget"] in budgets
                    for r in doc["decisions"]
                )
                and doc["noise_tag"] == t
                and doc["registration"] == backend.binding
                and doc["pools_sha256"] == backend.pools_hash
                and doc["freeze_sha256"] == core.EXPECTED,
                f"Baseline binding mismatch {path}",
            )
            for b in core.BUDGETS:
                groups[t, b, label] = index(
                    [r for r in doc["decisions"] if r["budget"] in (0, b)]
                )
    for b, t, m, extra in schedule(root, scene, frozen):
        label = m["label"]
        if dynamic and b not in budgets:
            continue
        if sandbox and (label != "A5o" or (not dynamic and b != 32)):
            continue
        folder = (
            ref / "v4_campaign/seals_v4_campaign"
            if extra
            else ref / "lkf_ta_val_v4_search/seals_v4"
        )
        path = folder / scene / f"B{b}" / t / (label + ".seal.json")
        doc = core.checked(read(path), "seal_sha256")
        expected = dict(
            scene=scene,
            tag=t,
            budget=b,
            method=m,
            registration_sha256=backend.binding,
            freeze_sha256=freeze_hash,
            **extra,
            **AUDIT,
        )
        require(
            all(doc[k] == v for k, v in expected.items())
            and (t, b, label) not in groups,
            f"Campaign binding mismatch {path}",
        )
        rows = index(doc["decisions"])
        for h, row in rows.items():
            task = backend.tasks[t, h]
            require(
                row["budget"] == b and row["decision"]["method_id"] == m["method_id"],
                "Changed method or budget",
            )
            if sandbox:
                require(
                    all(k[2] in task.search_seeds[:2] for k in row["paid_keys"]),
                    "Invalid reference stream",
                )
            else:
                gate._audit_row(row, task, b, m, backend, t, cells)
        groups[t, b, label] = rows
    for (t, b, label), rows in groups.items():
        if not sandbox and label not in baseline_labels:
            continue  # Gate 5 already checked every incremental receipt.
        for h, row in rows.items():
            task = backend.tasks[t, h]
            keys = list(map(tuple, row["paid_keys"]))
            require(
                row["queries_used"]
                == row["decision"]["queries_used"]
                == len(keys)
                == len(set(keys))
                <= row["budget"]
                and row["decision"]["action"] in task.actions
                and row["decision"]["ranked"]
                and all(k[2] in task.search_seeds for k in keys)
                and all(row[k] == v for k, v in AUDIT.items()),
                f"Invalid ledger {scene}/{t}/{b}/{label}/{h}",
            )
            if not sandbox:
                for k, expected in zip(keys, row["cell_hashes"], strict=True):
                    full = (t, h, *k)
                    if full not in cells:
                        cell = backend.load(full)
                        require(cell is not None, f"Missing sealed evidence {full}")
                        cells[full] = cell["cell_sha256"]
                    require(cells[full] == expected, "Changed sealed evidence")
    return groups


def search_counts(row, seed):
    return dict(Counter(a for _, a, s in row["paid_keys"] if s == seed))


@contextmanager
def _single_thread_env():
    # Spawn inherits these before NumPy and its native libraries are imported.
    names = (
        "OPENBLAS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    )
    previous = {k: os.environ.get(k) for k in names}
    try:
        os.environ.update(dict.fromkeys(names, "1"))
        yield
    finally:
        for k, value in previous.items():
            if value is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = value


def _init_worker(root, banks, scene, binding, settings, variants, budgets):
    global _worker_state
    ctx, backend, tasks = blind._bank(root, banks, dict(scene=scene, tracks=TRACKS), 1)
    require(backend.binding == binding, "Changed worker cache registration")
    _worker_state = ctx.adapter, backend, tasks, settings, variants, budgets


def _worker_history(key):
    return _history(key, *_worker_state)


def _history(key, adapter, backend, tasks, settings, variants, budgets, dynamic=True):
    tag, h = key
    task = tasks[key]
    macro = _HistoryMacro(adapter, replace(task, certification_seeds=()))
    # Share verified reads within a history, never the billed ledger.
    load = cache(backend.load) if dynamic else backend.load
    runner = replay
    if dynamic:
        runner = v51.replay if set(variants).issubset(v51.ACTIVE) else v5_gate.replay
    rows = []
    for b, (name, variant) in product(budgets, variants.items()):
        row, diag = runner(replace(task, budget=b), macro, tag, load, settings, variant)
        rows.append((b, name, row, diag))
    return rows


def _fill_keys(diagnostics, backend):
    keys = {
        tuple(k) for diag in diagnostics.values() for k in diag.get("missing_keys", ())
    }
    baselines = {(t, h, w, "u0", seed) for t, h, w, a, seed in keys if a != "u0"}
    keys.update(k for k in sorted(baselines - keys) if backend.load(k) is None)
    return [core.cell_dict(k) for k in sorted(keys)]


def scene_rows(
    root,
    banks,
    ref,
    scene,
    frozen,
    freeze_hash,
    variants,
    skipped,
    *,
    budgets=(32,),
    workers=1,
    manifests=None,
):
    ctx, backend, tasks = blind._bank(root, banks, dict(scene=scene, tracks=TRACKS), 1)
    ids = sorted({h for t, h in tasks})
    require(
        len(ids) == SCENES[scene] and set(tasks) == set(product(TRACKS, ids)),
        "Unexpected admitted histories",
    )
    dynamic = manifests is not None
    groups = load_groups(
        root,
        ref,
        scene,
        backend,
        frozen,
        freeze_hash,
        bool(variants),
        skipped,
        **({"dynamic": True, "budgets": budgets} if dynamic else {}),
    )
    if dynamic:
        require(
            set(product(TRACKS, budgets, ["A5o"])) <= set(groups),
            "Incomplete A5o panel",
        )
    spec = panel_spec(frozen, scene, ctx)
    system = frozen["evaluation_system"]
    rule = Rule(**system["modes"]["M-Mitig"])
    diagnostics = {}
    if variants:
        batch = gate._preset(root, BATCHES[-1])
        _, supp = campaign._protocols(root, batch)
        _, settings, _ = campaign._methods(dict(methods=["A5o"]), frozen, supp, scene)[
            0
        ]
        for (tag, h), task in tasks.items():
            require(
                not set(task.search_seeds).intersection(
                    ctx.histories[h]["final_evaluation_seeds"]
                ),
                "Overlapping search and evaluation streams",
            )
        if workers > 1:
            with (
                _single_thread_env(),
                ProcessPoolExecutor(
                    max_workers=workers,
                    mp_context=multiprocessing.get_context("spawn"),
                    initializer=_init_worker,
                    initargs=(
                        root,
                        banks,
                        scene,
                        backend.binding,
                        settings,
                        variants,
                        budgets,
                    ),
                ) as pool,
            ):
                results = list(pool.map(_worker_history, tasks))
        else:
            results = (
                _history(
                    key,
                    ctx.adapter,
                    backend,
                    tasks,
                    settings,
                    variants,
                    budgets,
                    dynamic,
                )
                for key in tasks
            )
        for (tag, h), rows in zip(tasks, results, strict=True):
            for b, name, row, diag in rows:
                groups.setdefault((tag, b, name), {})[h] = row
                diagnostics[tag, b, name, h] = diag
        if dynamic and not set(variants).issubset(v51.ACTIVE):
            manifests[scene] = _fill_keys(diagnostics, backend)
    # The held-out reader is reached only after every decision in this scene is fixed.
    vault = banks / f"{scene}_ta_val_truth"
    ctx = replace(
        ctx,
        histories={h: ctx.histories[h] for h in ids},
        preset=dict(ctx.preset, truth_archive=str(vault)),
    )
    expected = (
        frozen["holdout_blind_attestation"]["lkf_archive_custody_sha256"][
            "lkf_ta_val_truth_index"
        ]
        if scene == "lkf"
        else gate._preset(root, "paper_b_stage25_selection")["panels"][scene]["truth"]
    )
    data, oracle = gate._truth(ctx, tasks, spec, {"truth": expected})
    if not variants:
        for t, b in product(TRACKS, core.BUDGETS):
            groups[t, b, "Oracle"] = oracle
    for tax in ("Tax-S", "Tax-H"):
        panels = {
            h: gate._panel(orders, spec, tax, rule) for h, (_, orders) in data.items()
        }
        for (tag, b, label), rows in groups.items():
            if dynamic and label == "A5o":
                continue
            for delivery, h in product(system["delivery_modes"], ids):
                refrow = groups[tag, b, "A5o"][h]
                seed = tasks[tag, h].search_seeds[0]

                def score(row):
                    return gate._score(
                        f"{scene}/{h}", row, data[h][0], delivery, panels[h]
                    )

                base = score(refrow)
                current = score(rows[h]) if rows[h] is not None else (None, None)
                diag = diagnostics.get(
                    (tag, b, label, h),
                    dict(
                        cache_misses=0,
                        search_by_action=search_counts(refrow, seed)
                        if label == "A5o"
                        else {},
                    ),
                )
                yield (
                    (tag, b, tax, delivery, label),
                    (scene, h, current, base, diag, search_counts(refrow, seed)),
                )


def aggregate(key, items, contract, variants):
    tag, b, tax, delivery, label = key
    method = report.method_display_name(
        "A5o" if label in variants and label not in contract["methods"] else label,
        lang="en",
        contract=contract,
    )
    fields = dict(
        track=tag,
        budget=b,
        taxonomy=tax,
        mode="M-Mitig",
        delivery=delivery,
        method=method,
        variant=label if label in variants else "",
        ranked=label != "Oracle",
    )
    details = []
    if variants:
        for scene, h, (action, r), (original, ref), diag, by_action in items:
            details.append(
                dict(
                    **fields,
                    scene=scene,
                    history=h,
                    action=action,
                    reference_action=original,
                    changed=action != original if r else None,
                    cache_closed=r is not None,
                    grade=r.grade if r else None,
                    reference_grade=ref.grade,
                    triggered=r.conditional_triggered if r else None,
                    reference_triggered=ref.conditional_triggered,
                    opportunity=ref.has_opportunity,
                    reference_search_by_action=by_action,
                    **{k: v for k, v in diag.items() if k != "cache_closed"},
                    result=metrics([r]) if r else None,
                    reference=metrics([ref]),
                )
            )
    summaries = []
    tests = []
    for scene in (*SCENES, "pooled"):
        subset = [i for i in items if i[0] == scene or scene == "pooled"]
        if not subset:
            continue
        pairs = [(i[2][1], i[3][1]) for i in subset if i[2][1] is not None]
        meta = dict(scene=scene, **fields)
        summary = dict(
            **meta,
            histories=len(subset),
            scored=len(pairs),
            missing_histories=len(subset) - len(pairs),
            cache_misses=sum(i[4]["cache_misses"] for i in subset),
            **metrics([r for r, _ in pairs]),
        )
        if variants:
            summary["action_changes"] = sum(
                i[2][1] is not None and i[2][0] != i[3][0] for i in subset
            )
            summary["cache_closed_histories"] = len(pairs)
            summary.update(
                {"reference_" + k: v for k, v in metrics([r for _, r in pairs]).items()}
            )
            summary.update(
                closed_histories=len(pairs),
                closed_opportunities=sum(
                    ref.has_opportunity is True for _, ref in pairs
                ),
                v4_same_subset_recall_pct=summary["reference_intervention_recall_pct"],
                v4_same_subset_precision_pct=summary[
                    "reference_intervention_precision_pct"
                ],
                v4_same_subset_degradation_pct=summary[
                    "reference_baseline_degradation_rate_pct"
                ],
                net_recall_hits_vs_v4=sum(
                    int(r.acted and r.feasible is True)
                    - int(ref.acted and ref.feasible is True)
                    for r, ref in pairs
                ),
            )
            for name, index in (
                ("search_by_action", 4),
                ("reference_search_by_action", 5),
            ):
                total = Counter()
                for i in subset:
                    if i[2][1] is not None:
                        total.update(
                            i[index]["search_by_action"] if index == 4 else i[index]
                        )
                summary[name] = dict(total)
        summaries.append(summary)
        if label not in ("A5o", "Oracle"):
            for endpoint in (
                "recall",
                "false_intervention",
                "hard_violated",
                "any_violated",
                "degraded_vs_baseline",
            ):

                def value(r):
                    if endpoint == "recall":
                        return r.feasible if r.has_opportunity is True else None
                    if endpoint == "false_intervention":
                        return r.acted if r.has_opportunity is False else None
                    return getattr(r, endpoint)

                tests.append(
                    dict(
                        **meta,
                        endpoint=endpoint,
                        **mcnemar((value(r), value(ref)) for r, ref in pairs),
                    )
                )
    return summaries, tests, details


def missing_keys(details):
    """Unique physical cells across deliveries, taxonomies and budgets."""
    result = {}
    variants = dict.fromkeys(r["variant"] for r in details)
    for scope in ("B32", "all"):
        buckets = {name: set() for name in (*variants, "union")}
        for r in details:
            if scope == "B32" and r["budget"] != 32:
                continue
            for key in r.get("missing_keys", ()):
                cell = (r["scene"], *key)
                buckets[r["variant"]].add(cell)
                buckets["union"].add(cell)
        result[scope] = {}
        for name, cells in buckets.items():
            counts = Counter((scene, t, s) for scene, t, h, w, a, s in cells)
            result[scope][name] = dict(
                count=len(cells),
                keys=sorted(cells, key=str),
                by_scene_track_seed=[
                    dict(scene=sc, track=t, seed=s, count=n)
                    for (sc, t, s), n in sorted(counts.items())
                ],
            )
    return result


def export(folder, plan, summary, tests, details, manifests=None):
    folder.mkdir(parents=True, exist_ok=False)
    mode = STEP0_PRESETS.get(plan.get("preset"))
    ordered = mode == "v5_1_gate"

    def encode(x):
        return json.dumps(x, ensure_ascii=False, allow_nan=False)

    (folder / "run.json").write_text(encode(plan), encoding="utf8")
    for name, rows in (
        ("summary", summary),
        ("mcnemar", tests),
        ("histories", details),
    ):
        if not rows:
            continue
        if not ordered:
            (folder / f"{name}.json").write_text(encode(rows), encoding="utf8")
        with (folder / f"{name}.csv").open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=list(dict.fromkeys(k for r in rows for k in r))
            )
            writer.writeheader()
            for row in rows:
                writer.writerow(
                    {
                        k: encode(v) if isinstance(v, (dict, list)) else v
                        for k, v in row.items()
                    }
                )
    ref = plan["reference"]
    lines = [
        "# Paper B · Step 0",
        "",
        "FZM and ITW are internal. LKF is external. Pooling is descriptive.",
        f"Two-sided exact McNemar vs {ref}. The table shows recall p-values. See mcnemar.csv for all endpoints.",
        "Oracle is unranked. Rates and relative cost changes are percentages.",
    ]
    dynamic = mode in ("v5_gate", "v5_1_gate")
    if dynamic:
        # Standalone report exports have no backend to verify baseline availability.
        for scene, cells in ({} if ordered else manifests or {}).items():
            (folder / f"missing_cells_{scene}.json").write_text(
                encode(cells), encoding="utf8"
            )
        (folder / "missing_keys.json").write_text(
            encode(missing_keys(details)), encoding="utf8"
        )
        version = "V5.1" if ordered else "V5"
        lines += [
            f"Each rate shows {version} / paired V4 (%). Unique missing keys are first misses only. Recheck after filling them."
        ]
    if plan.get("skipped_baseline_seals"):
        lines += [
            "",
            "## Missing baseline seals excluded from the corresponding pools",
            "",
        ]
        lines += [f"- `{entry['path']}`" for entry in plan["skipped_baseline_seals"]]
    if details:
        lines += [
            "Only cache-closed pairs enter comparisons. Replay stops on the first missing cell. "
            "Miss counts are observed requests. See histories.csv for keys, attempts and action counts."
        ]

    def lookup(r):
        return tuple(
            r[k]
            for k in (
                "scene",
                "track",
                "budget",
                "taxonomy",
                "delivery",
                "method",
                "variant",
            )
        )

    p = {lookup(r): r["p_value"] for r in tests if r["endpoint"] == "recall"}

    def fmt(v):
        return "—" if v is None else f"{v:.3g}"

    sections = defaultdict(list)
    for r in summary:
        sections[r["scene"], r["track"], r["taxonomy"], r["delivery"]].append(r)
    for key, rows in sections.items():
        if dynamic:
            lines += [
                "",
                "## " + " · ".join(key),
                "",
                "|B|Variant|Closed/total|Opportunities|Missing keys|Recall|Precision|Degradation|Δ hits|p|",
                "|" + "---|" * 10,
            ]
            for r in sorted(rows, key=lambda r: (r["budget"], r["variant"])):
                rates = [
                    fmt(r[k]) + " / " + fmt(r["reference_" + k])
                    for k in (METRICS[0], METRICS[1], METRICS[5])
                ]
                lines.append(
                    "|"
                    + "|".join(
                        map(
                            str,
                            [
                                r["budget"],
                                r["variant"],
                                f"{r['scored']}/{r['histories']}",
                                r["closed_opportunities"],
                                r["cache_misses"],
                                *rates,
                                r["net_recall_hits_vs_v4"],
                                fmt(p.get(lookup(r))),
                            ],
                        )
                    )
                    + "|"
                )
            continue
        lines += [
            "",
            "## " + " · ".join(key),
            "",
            "|B|Method|Scored/total|Misses|Recall|Precision|FPR|Hard|Any|Degradation|Δ cost|Queries|p|",
            "|" + "---|" * 13,
        ]
        for r in sorted(rows, key=lambda r: r["budget"]):
            lines.append(
                "|"
                + "|".join(
                    [
                        str(r["budget"]),
                        r["variant"] or r["method"],
                        f"{r['scored']}/{r['histories']}",
                        str(r["cache_misses"]),
                        *(fmt(r[k]) for k in METRICS),
                        fmt(p.get(lookup(r))),
                    ]
                )
                + "|"
            )
    (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf8")


def command(args, cfg):
    require(
        args.stage in ("plan", "evaluate")
        and not any(
            (
                args.initializer,
                args.policy,
                args.assessment,
                args.frozen_workspace,
            )
        ),
        "Step 0 accepts only offline plan/evaluate",
    )
    root = args.workspace.resolve()
    ordered = STEP0_PRESETS.get(args.preset) == "v5_1_gate"
    dynamic = ordered or cfg["mode"] == "v5_gate"
    active = v51.ACTIVE if ordered else V5_ACTIVE
    workers = 1 if args.workers is None else args.workers
    require(
        workers > 0 and (dynamic or workers == 1),
        "Expected positive --workers (only 1 outside V5 gate)",
    )
    if args.config:
        overlay = read(args.config)
        allowed = set(cfg) & {"bank_root", "seal_root", "variants"}
        if dynamic:
            allowed.add("budgets")
        require(
            isinstance(overlay, dict) and overlay.keys() <= allowed,
            "Unknown Step 0 override",
        )
        cfg = {**cfg, **overlay}
    banks = (root / cfg["bank_root"]).resolve()
    ref = (args.reference or root / cfg["seal_root"]).resolve()
    if dynamic:
        policies = v51.VARIANTS if ordered else v5_gate.VARIANTS
        names = cfg["variants"]
        budgets = cfg.get("budgets", list(core.BUDGETS))
        for label, values, registry, kind in (
            ("variants", names, policies, str),
            ("budgets", budgets, core.BUDGETS, int),
        ):
            require(
                isinstance(values, list)
                and values
                and all(type(v) is kind and v in registry for v in values)
                and len(set(values)) == len(values),
                f"Invalid V5 {label}",
            )
        variants = {n: policies[n] for n in names}
    else:
        variants = {
            name: Variant(**params) for name, params in cfg.get("variants", {}).items()
        }
        budgets = [32] if variants else core.BUDGETS
    release = None
    if ordered or args.preset == "paper_b_v5_champion_eval":
        validate = (
            report.validate_v5_1_freeze_alignment
            if ordered
            else report.validate_v5_freeze_alignment
        )
        try:
            release = validate(root)
        except AssertionError as exc:
            version = "V5.1" if ordered else "V5"
            raise ValueError(f"{version} freeze check failed: {exc}") from exc
        alignment = release["upstream_v4"]
    else:
        alignment = report.validate_freeze_alignment(root)
    contract = report.load_contract(root)
    require(
        cfg["id"] == args.preset
        and cfg["mode"] == STEP0_PRESETS.get(args.preset)
        and bool(variants) == (dynamic or cfg["mode"] == "v5_sandbox")
        and all(
            n and (n not in contract["methods"] or (dynamic and n in active))
            for n in variants
        ),
        "Invalid diagnostic variants",
    )
    batch = gate._preset(root, BATCHES[0])
    frozen, _ = campaign._protocols(root, batch)
    counts = {s: len(list(schedule(root, s, frozen))) for s in SCENES}
    require(counts == dict(fzm=88, itw=88, lkf=88), "Unexpected campaign schedule")
    plan = dict(
        preset=cfg["id"],
        bank_root=str(banks),
        seal_root=str(ref),
        scenes=SCENES,
        tracks=TRACKS,
        budgets=budgets,
        mode="M-Mitig",
        taxonomies=["Tax-S", "Tax-H"],
        deliveries=frozen["evaluation_system"]["delivery_modes"],
        variants={n: asdict(v) for n, v in variants.items()},
        new_simulations=0,
        reference=report.method_display_name("A5o", lang="en", contract=contract),
        freeze_sha256=batch["expected_freeze_sha256"],
        reporting_sha256=sha(root / report.CONTRACT_RELPATH),
        verified=alignment["freeze_sources_verified"],
    )
    if release is not None:
        if ordered:
            plan["v5_1_freeze_sha256"] = release["v5_1_freeze_sha256"]
            plan["v5_1_sources_verified"] = release["v5_1_sources_verified"]
            plan["fallback_rule_limit"] = v51.FALLBACK_RULE_LIMIT
            release = release["upstream_v5"]
        plan["v5_freeze_sha256"] = release["v5_freeze_sha256"]
        plan["v5_sources_verified"] = release["v5_sources_verified"]
    if args.stage == "plan":
        return plan
    require(
        args.out is not None or "default_out" in cfg,
        "Supply --out for a new report directory",
    )
    folder = (args.out or root / cfg["default_out"]).resolve()
    # Only the designated, new V5.1 staging directory may sit alongside seals.
    staging = ordered and folder == root / V51_SOURCE and ref == root / "out"
    require(
        not folder.exists()
        and not folder.is_relative_to(banks)
        and (staging or not folder.is_relative_to(ref)),
        "Use a new output directory outside the input roots",
    )
    skipped = plan["skipped_baseline_seals"] = []
    manifests = {} if dynamic else None
    groups = defaultdict(list)
    for scene in SCENES:
        for key, item in scene_rows(
            root,
            banks,
            ref,
            scene,
            frozen,
            plan["freeze_sha256"],
            variants,
            skipped,
            budgets=budgets,
            workers=workers,
            manifests=manifests,
        ):
            groups[key].append(item)
    summary, tests, details = [], [], []
    for key, items in groups.items():
        tag, _, _, _, label = key
        excluded = {
            r["scene"] for r in skipped if r["track"] == tag and r["method"] == label
        }
        expected = {s: n for s, n in SCENES.items() if s not in excluded}
        require(Counter(i[0] for i in items) == expected, "Incomplete scene panel")
        a, b, c = aggregate(key, items, contract, variants)
        summary.extend(a)
        tests.extend(b)
        details.extend(c)
    export(folder, plan, summary, tests, details, manifests)
    return dict(
        **plan, out=str(folder), summary_rows=len(summary), paired_tests=len(tests)
    )
