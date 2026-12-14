"""Scene-neutral, read-only multi-order replay for sealed Paper B v2 banks.

Separates search, independent confirmation, and held-out evaluation across
pairwise distinct native random-seed orders (M >= 3), launching zero native
simulations and verifying archive SHA-256 bindings before reading outcomes.
"""

from collections import Counter, defaultdict
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import dataclass, replace
from itertools import combinations, permutations
from pathlib import Path
from random import Random
import re
from statistics import mean
import tempfile
from time import perf_counter

from ..evaluation.open_scene_metrics import ActionFactV2, _facility_evidence, score_task_v2
from ..evaluation.urban_oracle_v2 import classify_history_v2, classify_panel_v2
from ..methods.assessment.paper_b_v2.deep_ens import DeepEnsCalibrationRecord, _AlphaposeWorker, train_b5_deep_ensemble
from ..methods.assessment.paper_b_v2.feedback import FeedbackCalibrationRecord, fit_b1_calibration
from ..methods.assessment.paper_b_v2.query_ledger import ArchiveTableBackend, signed_archive_outcome
from ..methods.assessment.paper_b_v2.contracts import (
    REGIMES, BenchmarkTask, BranchOutcome, ObservationPacket, WorldState, select_minimax_regret,
)
from ..methods.assessment.paper_b_v2.adapters.fuzimiao import TRACK_A as FUZIMIAO_TRACK_A
from ..methods.assessment.paper_b_v2.interfaces import (
    ObservablePolicy, ObservationModel, REASONS, feature_hints, solve_observable_rectangle,
)
from ..methods.assessment.paper_b_v2.physres_v3 import RESOLUTION_STATUSES
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, read, sha
from .paper_b_v2_diagnostic import (
    METHODS, TRACK_NAMES, _exact_score_inventory, _json, _num, _oracle, _pct, _ratio, _require,
    _table, fidelity, summarize_replay,
)


MULTI_ORDER_REPORT = Path("doc/record/2026-12-09_三次序原生验证与Ours对比评估.md")
MULTI_ORDER_DATA = Path("doc/record/assets/2026-12-09_multi_order_eval.json")
DEFAULT_MULTI_BUDGETS = (12, 16, 24, 32)
ABLATION_SPECS = (
    ("Ours-noPhys", "Ours", {"enable_physics_base": False}),
    ("Ours-noConfirm", "Ours", {"enable_confirmation": False}),
    ("Ours-noConfirm-noOCBA", "Ours", {"enable_confirmation": False, "enable_boundary_ocba": False}),
)
V22_SPECS = tuple(
    (label, "Ours-v2.2", dict(enable_utilization_expansion=util, enable_sign_conflict_guard=conflict,
                             enable_structural_risk=struct))
    for label, util, conflict, struct in (
        ("Ours-v2.2-const", False, False, False),
        ("Ours-v2.2-util", True, False, False),
        ("Ours-v2.2-conflict", False, True, False),
        ("Ours-v2.2", True, True, True),
    )
)
V3_SPECS = (
    ("Ours-v3", "Ours-v3", {}),
    ("Ours-v3-linear", "Ours-v3", {"solver_mode": "linear"}),
    ("Ours-v3-noLowRank", "Ours-v3", {"enable_signed_low_rank": False}),
    ("Ours-v3-depth", "Ours-v3", {"confirmation_mode": "depth"}),
)
CONFIRM_METHODS = (*(s[0] for s in V3_SPECS), "B6", "B7", "Ours", "Ours-noPhys", "Ours-v2.2-depth", *(s[0] for s in V22_SPECS))


@dataclass(frozen=True)
class MultiOrderHistory:
    task: BenchmarkTask
    track: str
    bank: str
    native_seeds: tuple[int, ...]
    outcomes: tuple[Mapping, ...]
    facts: tuple[Mapping, ...]
    classification: Mapping
    per_order_classifications: tuple[Mapping, ...]
    stochasticity: Mapping
    order_tasks: tuple[BenchmarkTask, ...] = ()
    verification: Mapping | None = None

    def task_for_order(self, index):
        return self.order_tasks[index] if self.order_tasks else self.task


def _order_panel(outcomes):
    return {
        w: {a: {"margin": r.margin, "J": r.J, "effective": r.effective} for a, r in arms.items()}
        for w, arms in outcomes.items()
    }


def _build_facts(task, outcomes, order_tag):
    _require(
        set(outcomes) == {w.world_id for w in task.pool}
        and all(set(row) == set(task.actions) for row in outcomes.values()),
        f"Incomplete world/action panel: {task.history_id}/{order_tag}",
    )
    expected = {
        (r["facility"], r["metric"])
        for row in outcomes.values()
        for arm in row.values()
        for r in (arm.facility_summaries or ())
    }
    bund = task.scene_id == "bund_v2041_crossing_r3b"
    facts = {}
    for w, row in outcomes.items():
        facts[w] = {}
        for a, arm in row.items():
            records = arm.facility_summaries or ()
            safety = (_bund_safety(records, expected) if bund
                      else _facility_evidence(records, expected))
            _require(
                safety.violated is not None and safety.violated == (not arm.safe),
                f"Missing evidence or sign mismatch: {task.history_id}/{order_tag}/{w}/{a}",
            )
            if arm.facility_margins:
                _require(
                    abs(arm.margin - max(arm.facility_margins.values())) <= (1e-12 if bund else 0),
                    f"Signed margin disagrees with facility max: {task.history_id}/{order_tag}/{w}/{a}",
                )
            facts[w][a] = ActionFactV2(safety, int(safety.violated), 0, arm.J, records, arm.effective)
    return facts


def _stochasticity_summary(task, outcomes_by_order, facts_by_order):
    n_orders = len(outcomes_by_order)
    by_action = {}
    flips = []
    facility_exceedances = Counter()
    for a in task.actions:
        safe_count = 0
        j_values = []
        for w in task.pool:
            wid = w.world_id
            per_order = {}
            for k in range(n_orders):
                arm = outcomes_by_order[k][wid][a]
                per_order[f"o{k}"] = bool(arm.safe)
                safe_count += int(arm.safe)
                j_values.append(float(arm.J))
                for rec in (arm.facility_summaries or ()):
                    if rec.get("exceedance"):
                        facility_exceedances[f"{rec['facility']}::{rec['metric']}"] += 1
            if len(set(per_order.values())) > 1:
                flips.append({"world_id": wid, "action": a, "safe_by_order": per_order})
        total = len(task.pool) * n_orders
        by_action[a] = {
            "safe": safe_count,
            "total": total,
            "safe_rate": _ratio(safe_count, total),
            "mean_J": mean(j_values) if j_values else None,
        }
    total_pairs = len(task.pool) * len(task.actions)
    agree = total_pairs - len(flips)
    return {
        "orders": n_orders,
        "world_action_pairs": total_pairs,
        "cross_order_agreed_pairs": agree,
        "cross_order_agreement_rate": _ratio(agree, total_pairs),
        "boundary_flip_count": len(flips),
        "boundary_flips": flips,
        "by_action": by_action,
        "facility_exceedances": dict(facility_exceedances.most_common()),
    }


def _history(task, bank, seeds, outcomes, verification, order_tasks=()):
    facts, labels = [], []
    panel = {w.world_id: {a: {} for a in task.actions} for w in task.pool}
    for k, (seed, rows) in enumerate(zip(seeds, outcomes, strict=True)):
        facts.append(_build_facts(task, rows, f"o{k}"))
        single = _order_panel(rows)
        labels.append(classify_panel_v2(single, task.actions, task.hurdles, task.centre.world_id,
                                        verification, task.tau_cond))
        for wid, arms in single.items():
            for arm, values in arms.items():
                panel[wid][arm][seed] = values
    pooled = classify_history_v2(panel, task.actions, task.hurdles, task.centre.world_id,
                                 verification, seeds, task.tau_cond, expected_worlds=len(task.pool),
                                 expected_seeds=len(seeds))
    return MultiOrderHistory(task, task.metadata["track"], bank, seeds, tuple(outcomes), tuple(facts),
                             pooled, tuple(labels), _stochasticity_summary(task, outcomes, facts),
                             tuple(order_tasks), verification)


def _parts(root, adapter_id, result):
    manifest = root / "multi_order_parts.json"
    if manifest.is_file():
        data = read(manifest)
        valid = {adapter_id}
        if result == "results.json":
            valid.add("bund_v2041")
        _require(data.get("adapter", adapter_id) in valid and isinstance(data["parts"], list),
                 "Wrong multi-order adapter or parts")
        paths = [(root / name).resolve() for name in data["parts"]]
        _require(all(path.is_relative_to(root.resolve()) for path in paths), "Part outside bank")
    else:
        paths = sorted(path for path in root.iterdir() if (path / "probe_plan.json").is_file())
    _require(paths and len(set(paths)) == len(paths) and all((p/result).is_file() for p in paths),
             "Incomplete or duplicate order parts")
    return paths


def _fzm_part(root, adapter, *, composite):
    from ..experiments import track_b_regime_probe as probe

    plan = read(root / "probe_plan.json")
    evaluation = read(root / "probe_evaluation.json")
    plan_id = digest(plan)
    _require(evaluation["probe_sha256"] == plan_id and plan["scene"] == adapter.scene
             and evaluation["formal_benchmark_allowed"] is False and evaluation["included_in_main_denominator"] is False
             and plan["formal_benchmark_allowed"] is False and plan["included_in_main_denominator"] is False,
             "Changed or misbound B3 probe plan")
    registered = plan["preset"]["candidates"]
    actual = [{**c, "corner_states": [{"id": w["id"], "state": w["state"]} for w in c["corner_states"]]}
              for c in plan["candidates"]]
    _require(registered == actual, "Changed registered B3 candidates")
    groups = defaultdict(dict)
    paths = []
    for candidate in plan["candidates"]:
        cid = candidate["id"]
        match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9_.-]*)_o(0|[1-9][0-9]*)", cid)
        _require(match, f"Invalid order candidate: {cid}")
        group, index = match[1], int(match[2])
        _require(index not in groups[group], f"Duplicate candidate: {cid}")
        groups[group][index] = (candidate, root, plan_id)
        paths.extend(f"scores/{cid}/o0/w{i}.json" for i in range(len(candidate["corner_states"])))
    _exact_score_inventory(root, paths)
    # Rebuild the native report using the probe verifier (including Wine
    # receipts, world/seed bindings, quality schema and content seals).
    expected = probe._evaluate(root, plan, plan_id)
    _require(all(evaluation.get(k) == v for k, v in expected.items()), "Changed B3 probe evaluation")
    if "rolling_flow_sensitivity" in evaluation or composite:
        from ..evaluation.fuzimiao_replay import sensitivity
        _require(evaluation.get("rolling_flow_sensitivity") == sensitivity(root, plan), "Changed B3 sensitivity")
    return plan, groups


def load_fuzimiao_multi_order_bank(root, adapter=None, *, bank=None):
    """Verify B3 probe seals and join separately registered o0 panels by native order."""
    from ..evaluation.lkf_replay import QUALITY
    from ..experiments import track_b_regime_probe as probe
    from ..methods.assessment.paper_b_v2.adapters.fuzimiao import (
        FuzimiaoSceneAdapter, load_fuzimiao_task_from_bank, observation_path,
    )

    root = Path(root)
    adapter = adapter or FuzimiaoSceneAdapter()
    direct = (root/"probe_plan.json").is_file()
    parts = [root] if direct else _parts(root, adapter.scene_id, "probe_evaluation.json")
    groups, plans, reports = defaultdict(dict), [], []
    for part in parts:
        plan, candidates = _fzm_part(part, adapter, composite=not direct)
        if not direct:
            _require("sources" in plan and (not plans or all(plan[k] == plans[0][k]
                     for k in ("scene", "capacity", "protocol", "sources"))), "Mixed B3 part inputs")
        plans.append(plan)
        reports.append(sha(part / "probe_evaluation.json"))
        for base, entries in candidates.items():
            _require(not groups[base].keys() & entries.keys(), "Duplicate candidate across parts")
            groups[base].update(entries)
    n = len(next(iter(groups.values()), {}))
    _require(n >= 3 and all(set(g) == set(range(n)) for g in groups.values()),
             "Require matching contiguous orders (M >= 3)")
    histories, seals = [], {}
    for base, group in groups.items():
        seeds = tuple(group[k][0]["seed"] for k in range(n))
        _require(len(set(seeds)) == n, f"Require distinct native seeds: {base}")
        tasks, orders = [], []
        for k in range(n):
            candidate, part, plan_id = group[k]
            cid = candidate["id"]
            task = load_fuzimiao_task_from_bank(part, f"fzm-{base}", adapter=adapter, candidate_id=cid)
            # Planned population hashes and counts are seed-dependent.
            _require(not tasks or (task.pool == tasks[0].pool and candidate["demand"] == group[0][0]["demand"]
                                   and candidate["target_regime"] == group[0][0]["target_regime"]),
                     f"Changed ordered corner states: {cid}")
            tasks.append(task)
            obs_hash = sha(observation_path(part, cid))
            rows, prefixes = {}, set()
            for i, world in enumerate(task.pool):
                path = probe._score_path(part, cid, i)
                box = read(path)
                seal = box.pop("content_sha256")
                _require(digest(box) == seal and set(box["quality"]) == QUALITY
                         and all(v is True for v in box["quality"].values()), f"Invalid seal or quality: {path}")
                seals[path.resolve().relative_to(root.resolve()).as_posix()] = seal
                corner = candidate["corner_states"][i]
                _require(box["binding"] == probe._binding(plan_id, candidate, i, corner),
                         f"Misbound B3 cell: {path}")
                for arm, receipt in box["receipts"].items():
                    native = receipt["receipt"]
                    _require(native["seed"] == seeds[k] and native["action"] == arm
                             and native["public_observation_sha256"] == obs_hash
                             and native.get("population_sha256") == corner.get("planned_population_sha256"),
                             f"Mispaired B3 receipt: {path}")
                    prefixes.add(native["preissue_state_sha256"])
                rows[world.world_id] = {
                    arm: signed_archive_outcome(BranchOutcome(**box["scores"][arm],
                                                facility_summaries=box["facility_summaries"][arm]), {})
                    for arm in task.actions
                }
            _require(len(prefixes) == 1, f"Mixed B3 prefixes: {cid}")
            # B3 marks a successful reference run effective. In v2, u0 is never an intervention.
            for arms in rows.values():
                arms["u0"] = replace(arms["u0"], effective=False)
            orders.append(rows)
        histories.append(_history(tasks[0], bank or root.name, seeds, orders, {}, tasks))
    return histories, dict(path=str(root), scene_id=adapter.scene_id, track="B", certification_orders=n,
                           formal_benchmark_allowed=False, final_evaluation_used=False, probe_sha256=digest(plans[0] if direct else plans),
                           evaluation_sha256=reports[0] if direct else digest(reports), score_manifest_sha256=digest(seals))


def _fuzimiao_track_a_task(adapter, hid, doc, size):
    from ..methods.assessment.paper_b_v2.adapters.fuzimiao import PUBLIC_FIELDS

    packet = doc["packet"]
    issue = adapter.scene["issue_s"]
    readings = packet["observations"]
    _require(doc["history_id"] == hid and packet["issue_time"] == issue and readings
             and all(r["camera"] in adapter.scene["observations"]["public"]
                     and 0 <= r["observed_at"] <= r["available_at"] <= issue for r in readings),
             f"Invalid public Track A packet: {hid}")
    public = [{k: r[k] for k in ("camera", "observed_at", "available_at", *PUBLIC_FIELDS) if k in r}
              for r in readings]
    names = adapter.feature_names
    obs = ObservationPacket(issue, public, names, adapter.feature_bounds)
    worlds = doc["pool"]["worlds"]
    _require(len(worlds) == size and all(set(w["state"]) == set(names) for w in worlds),
             f"Invalid Track A world count or features: {hid}")
    pool = tuple(WorldState(i, {k: w["state"][k] for k in names}, tuple(w["state"][k] for k in names),
                            w["distance"], w.get("support")) for i, w in enumerate(worlds))
    return BenchmarkTask(adapter.scene_id, hid, adapter.actions, adapter.hurdles, 0.,
                         adapter.protocol["tau_cond"], obs, pool, (), (),
                         metadata={"track": "A", "scene_id": adapter.scene_id, "split": doc.get("split")})


def load_fuzimiao_track_a_multi_order_bank(bank_root, adapter=None, *, bank=None):
    """Load complete Track A orders. Pruned branches cannot serve as online lookups."""
    from ..methods.assessment.paper_b_v2.adapters.fuzimiao import FuzimiaoSceneAdapter

    root = Path(bank_root)
    adapter = adapter or FuzimiaoSceneAdapter(scene_id=FUZIMIAO_TRACK_A)
    path = root / "track_a_evaluation.json"
    report = read(path)
    n, size = report["orders"], report["pool_size"]
    _require(adapter.scene_id == FUZIMIAO_TRACK_A and report.get("adapter", "fzm_v3") == "fzm_v3"
             and type(n) is int and n >= 3 and type(size) is int and size > 0
             and report.get("actions", len(adapter.actions)) == len(adapter.actions),
             "Expected Qinhuai Track A world count and M >= 3 orders")
    results = report["results"]
    _require(results and len(results) == report.get("histories", len(results))
             == report.get("histories_evaluated", len(results))
             and all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", h) for h in results),
             "Incomplete Track A history inventory")
    _exact_score_inventory(root, (f"scores/{h}/o{o}/w{w}.json"
                                  for h in results for o in range(n) for w in range(size)))
    histories, scores, pools = [], {}, {}
    for hid, registered in results.items():
        summary = read(root / "history_summary" / f"{hid}.json")
        _require(summary == registered, f"Changed Track A history summary: {hid}")
        pool_path = root / "pools" / f"{hid}.json"
        pools[hid] = sha(pool_path)
        task = _fuzimiao_track_a_task(adapter, hid, read(pool_path), size)
        seeds, orders = [], []
        for o in range(n):
            rows = {}
            for w in task.pool:
                i = w.world_id
                name = f"scores/{hid}/o{o}/w{i}.json"
                box = read(root / name)
                scores[name] = digest(box)
                seed = box.get("seed")
                _require(box.get("history_id") == hid and box.get("order_index") == o
                         and box.get("world_index") == i and box.get("state") == w.features
                         and type(seed) is int and seed >= 0,
                         f"Misbound Track A score: {name}")
                if i == 0:
                    _require(seed not in seeds, f"Require distinct Track A seeds: {hid}")
                    seeds.append(seed)
                _require(seed == seeds[o] and set(box.get("scores", {})) == set(task.actions)
                         and set(box.get("facility_summaries", {})) == set(task.actions),
                         f"Mixed seed or incomplete Track A scores: {name}")
                rows[i] = {}
                for arm in task.actions:
                    score = box["scores"][arm]
                    outcome = BranchOutcome(**score, facility_summaries=box["facility_summaries"][arm])
                    if arm == "u0":
                        outcome = replace(outcome, effective=False)
                    rows[i][arm] = signed_archive_outcome(outcome, adapter.duration_thresholds)
            orders.append(rows)
        task = replace(task, certification_seeds=tuple(seeds))
        history = _history(task, bank or root.name, tuple(seeds), orders, {})
        _require(history.classification["regime"] == summary["regime"],
                 f"Recomputed Track A regime differs from bank: {hid}")
        histories.append(history)
    return histories, dict(path=str(root), scene_id=adapter.scene_id, track="A", pool_size=size,
                           certification_orders=n, formal_benchmark_allowed=False, final_evaluation_used=False,
                           evaluation_sha256=sha(path), score_manifest_sha256=digest(scores),
                           pool_manifest_sha256=digest(pools))


def _lkf_part(root, adapter):
    from ..experiments import track_b_regime_probe as probe

    plan = read(root / "probe_plan.json")
    evaluation = read(root / "probe_evaluation.json")
    plan_id = digest(plan)
    _require(evaluation["probe_sha256"] == plan_id and plan["scene"] == adapter.scene
             and evaluation["formal_benchmark_allowed"] is False and evaluation["included_in_main_denominator"] is False
             and plan["formal_benchmark_allowed"] is False and plan["included_in_main_denominator"] is False,
             "Changed or misbound LKF probe plan")
    registered = plan["preset"]["candidates"]
    actual = [
        {
            **{k: v for k, v in c.items() if k != "preissue_roster_sha256"},
            "corner_states": [
                {k: v for k, v in w.items() if k not in ("planned_population_sha256", "planned_arrivals")}
                for w in c["corner_states"]
            ],
        }
        for c in plan["candidates"]
    ]
    _require(registered == actual, "Changed registered LKF candidates")
    groups = defaultdict(dict)
    paths = []
    for candidate in plan["candidates"]:
        cid = candidate["id"]
        match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9_.-]*)_o(0|[1-9][0-9]*)", cid)
        _require(match, f"Invalid LKF order candidate: {cid}")
        group, index = match[1], int(match[2])
        _require(index not in groups[group], f"Duplicate LKF candidate: {cid}")
        groups[group][index] = (candidate, root, plan_id)
        paths.extend(f"scores/{cid}/o0/w{i}.json" for i in range(len(candidate["corner_states"])))
    _exact_score_inventory(root, paths)
    expected = probe._evaluate(root, plan, plan_id)
    _require(all(evaluation.get(k) == v for k, v in expected.items()), "Changed LKF probe evaluation")
    return plan, groups


def load_lkf_multi_order_bank(root, adapter=None, *, bank=None):
    """Verify LKF v3 probe seals and join separately registered o0 panels by native order."""
    from ..evaluation.lkf_replay import QUALITY
    from ..experiments import track_b_regime_probe as probe
    from ..methods.assessment.paper_b_v2.adapters.lkf import (
        LKFSceneAdapter, load_lkf_task_from_bank, observation_path,
    )

    root = Path(root)
    adapter = adapter or LKFSceneAdapter()
    direct = (root / "probe_plan.json").is_file()
    parts = [root] if direct else _parts(root, adapter.scene_id, "probe_evaluation.json")
    groups, plans, reports = defaultdict(dict), [], []
    for part in parts:
        plan, candidates = _lkf_part(part, adapter)
        if not direct:
            _require("sources" in plan and (not plans or all(plan[k] == plans[0][k]
                     for k in ("scene", "capacity", "protocol", "sources"))), "Mixed LKF part inputs")
        plans.append(plan)
        reports.append(sha(part / "probe_evaluation.json"))
        for base, entries in candidates.items():
            _require(not groups[base].keys() & entries.keys(), "Duplicate LKF candidate across parts")
            groups[base].update(entries)
    n = len(next(iter(groups.values()), {}))
    _require(n >= 3 and all(set(g) == set(range(n)) for g in groups.values()),
             "Require matching contiguous LKF orders (M >= 3)")
    histories, seals = [], {}
    for base, group in groups.items():
        seeds = tuple(group[k][0]["seed"] for k in range(n))
        _require(len(set(seeds)) == n, f"Require distinct LKF native seeds: {base}")
        tasks, orders = [], []
        for k in range(n):
            candidate, part, plan_id = group[k]
            cid = candidate["id"]
            task = load_lkf_task_from_bank(part, f"lkf-{base}", adapter=adapter, candidate_id=cid)
            _require(not tasks or (task.pool == tasks[0].pool and candidate["demand"] == group[0][0]["demand"]
                                   and candidate.get("target_regime") == group[0][0].get("target_regime")),
                     f"Changed ordered LKF corner states: {cid}")
            tasks.append(task)
            obs_hash = sha(observation_path(part, cid, first_corner=candidate["corner_states"][0]["id"]))
            rows, prefixes = {}, set()
            for i, world in enumerate(task.pool):
                path = probe._score_path(part, cid, i)
                box = read(path)
                seal = box.pop("content_sha256")
                _require(digest(box) == seal and set(box["quality"]) == QUALITY
                         and all(v is True for v in box["quality"].values()), f"Invalid LKF seal or quality: {path}")
                seals[path.resolve().relative_to(root.resolve()).as_posix()] = seal
                corner = candidate["corner_states"][i]
                _require(box["binding"] == probe._binding(plan_id, candidate, i, corner),
                         f"Misbound LKF cell: {path}")
                for arm, receipt in box["receipts"].items():
                    native = receipt["receipt"]
                    _require(native["seed"] == seeds[k] and native["action"] == arm
                             and native["public_observation_sha256"] == obs_hash
                             and native.get("population_sha256") == corner.get("planned_population_sha256"),
                             f"Mispaired LKF receipt: {path}")
                    prefixes.add(native["preissue_state_sha256"])
                rows[world.world_id] = {
                    arm: signed_archive_outcome(
                        BranchOutcome(**box["scores"][arm], facility_summaries=box["facility_summaries"][arm]),
                        adapter.duration_thresholds,
                    )
                    for arm in task.actions
                }
            _require(len(prefixes) == 1, f"Mixed LKF prefixes: {cid}")
            for arms in rows.values():
                arms["u0"] = replace(arms["u0"], effective=False)
            orders.append(rows)
        histories.append(_history(tasks[0], bank or root.name, seeds, orders, {}, tasks))
    return histories, dict(path=str(root), scene_id=adapter.scene_id, track="B", certification_orders=n,
                           formal_benchmark_allowed=False, final_evaluation_used=False,
                           probe_sha256=digest(plans[0] if direct else plans),
                           evaluation_sha256=reports[0] if direct else digest(reports),
                           score_manifest_sha256=digest(seals))


def _bund_outcome(branch, action, cfg):
    margins, records = {}, []
    persistence = cfg["persistence_s"]

    def add(name, metric, value, threshold, *, flow=False):
        ratio = value / threshold
        exceeded = ratio > 1 if flow else value >= threshold
        margins[f"{name}::{metric}"] = ratio - 1 if flow else (value - threshold + .5) / threshold
        # R3b records maxima, not event traces. Preserve missing timing.
        records.append(dict(facility=name, metric=metric, value=value, threshold=threshold,
                            exceedance=exceeded, first_exceed_s=None, phase="none", grid_complete=True,
                            max_continuous_s=None if flow else value, cumulative_s=None))

    for name, ref in cfg["service_reference_60s"].items():
        add(name, "rolling_flow", branch["flows"][name]["peak"], ref, flow=True)
    for name in cfg["grid_surfaces"]:
        add(name, "density", branch["surface"][name]["sustained"], persistence)
    for name, queue in branch["queues"].items():
        add(name, "queue_spill", queue["spill_s"], persistence)
    _require(abs(max(margins.values()) - branch["margin"]) <= 1e-12
             and (branch["margin"] > 0) == any(r["exceedance"] for r in records),
             "Bund branch margin disagrees with facilities")
    return BranchOutcome(branch["margin"], branch["J"], action != "u0" and bool(branch["effective"]),
                         margins, tuple(records))


def _bund_safety(records, expected):
    from ..evaluation.open_scene_metrics import Exceedance, Safety

    _require({(r["facility"], r["metric"]) for r in records} == expected, "Missing Bund facilities")
    events = []
    for r in records:
        if r["exceedance"]:
            extra = r["value"] - r["threshold"]
            events.append(Exceedance(r["facility"], r["metric"], extra, 100 * extra / r["threshold"],
                                     None, r["max_continuous_s"]))
    return Safety(True, max(events, key=lambda event: event.pct, default=None))


def load_bund_multi_order_bank(root, adapter=None, *, bank=None):
    from ..methods.assessment.paper_b_v2.adapters import BundSceneAdapter, load_bund_task_from_order

    root = Path(root)
    adapter = adapter or BundSceneAdapter()
    parts = _parts(root, adapter.scene_id, "results.json")
    _require(len(parts) >= 3, "Bund requires at least three orders")
    signature, seeds, hashes, reports, incomplete_unsafe = None, [], {}, [], {}
    for part in parts:
        plan, results = read(part/"probe_plan.json"), read(part/"results.json")
        preset, status = plan["preset"], results["status"]
        cfg, worlds, groups = plan["protocol"], preset["worlds"], preset["groups"]
        identity = digest([cfg, worlds, groups])
        expected_branches = {f"w{i}/{a}" for i in range(len(worlds)) for a in adapter.actions}
        _require(results["plan_sha256"] == digest(plan) and preset["adapter"] == "bund_v2041"
                 and preset["revision"] == 3 and cfg == adapter.protocol and signature in (None, identity)
                 and status["count"] == len(expected_branches)
                 and status["common_history"] is True and status["paired"] is True
                 and results["formal_benchmark_allowed"] is False and results["included_in_main_denominator"] is False
                 and set(results["groups"]) == set(groups) and groups
                 and set(results["branches"]) == expected_branches,
                 f"Changed or misbound Bund order: {part}")
        unclean_unsafe = []
        for bkey, branch in results["branches"].items():
            anomalies = branch.get("anomalies") or {}
            forbidden = {ak: av for ak, av in anomalies.items() if ak not in ("partial", "reversals") and av}
            _require(branch.get("failed", 0) == 0 and not forbidden
                     and branch.get("born", branch.get("people")) == branch.get("people"),
                     f"Invalid Bund branch integrity: {part}/{bkey}")
            unserved = branch.get("alive", 0) + branch.get("outside", 0)
            if branch["margin"] <= 0:
                _require(unserved == 0 and not anomalies.get("partial"),
                         f"Incomplete safe Bund branch: {part}/{bkey}")
            elif unserved > 0 or anomalies.get("partial"):
                if "travel_s" in branch:
                    expected_j = branch["travel_s"] + cfg["primary_terminal_s"] * unserved
                    _require(abs(branch["J"] - expected_j) <= 1e-6,
                             f"Bund terminal penalty mismatch: {part}/{bkey}")
                unclean_unsafe.append(bkey)
        if unclean_unsafe:
            incomplete_unsafe[part.name] = sorted(unclean_unsafe)
        _require(len({digest(r["visible"]) for r in results["branches"].values()}) == 1,
                 "Mixed Bund public histories")
        signature = identity
        seeds.append(preset["seed"])
        hashes[part.name] = sha(part/"results.json")
        reports.append(results)
    _require(len(set(seeds)) == len(parts), "Require distinct Bund seeds")
    histories = []
    for name, indices in groups.items():
        tasks = [load_bund_task_from_order(part, name, adapter=adapter) for part in parts]
        orders = [{f"w{i}": {a: _bund_outcome(report["branches"][f"w{i}/{a}"], a, cfg)
                              for a in adapter.actions} for i in indices} for report in reports]
        history = _history(tasks[0], bank or root.name, tuple(seeds), orders, {}, tasks)
        for label, report in zip(history.per_order_classifications, reports):
            diag = report["groups"][name].get("diagnostic")
            if diag is not None:
                _require(label["regime"] == diag["regime"], f"Bund group regime mismatch: {name}")
        histories.append(history)
    return histories, dict(path=str(root), scene_id=adapter.scene_id, track="B", certification_orders=len(seeds),
                           formal_benchmark_allowed=False, final_evaluation_used=False, evaluation_sha256=hashes,
                           score_manifest_sha256=digest(hashes), incomplete_unsafe_branches=incomplete_unsafe)


def load_multi_order_bank(root, adapter, *, task_loader, bank="multi-order"):
    """Verify archive bindings/inventory and load all M >= 3 native orders."""
    root = Path(root)
    reg_file, eval_file, release_file = (
        root / name for name in ("registration.json", "bank_evaluation.json", "release.json")
    )
    reg, evidence, release = map(read, (reg_file, eval_file, release_file))
    n_orders = reg["preset"]["certification_orders"]
    _require(
        release["registration_sha256"] == sha(reg_file)
        and release["evaluation_sha256"] == sha(eval_file)
        and release["score_sha256"] == evidence["score_sha256"]
        and type(n_orders) is int and n_orders >= 3
        and evidence["track_a"]["track"] == TRACK_NAMES["A"],
        f"Expected sealed Track A multi-order (M >= 3) bank release: {root}",
    )
    registered = reg["track_a"]
    labels = {r["id"]: r for r in evidence["track_a"]["records"]}
    _require(
        len(registered) == len(labels) == evidence["track_a"]["quality_passed"] and registered,
        f"Incomplete Track A multi-order label inventory: {root}",
    )
    archive = ArchiveTableBackend.from_bank(root, adapter=adapter)
    histories, score_paths = [], []
    for row in registered:
        h = row["id"]
        _require(labels[h]["status"] == "certified", f"Uncertified Track A history: {h}")
        raw_seeds = row["streams"]["label_certification"]
        _require(len(raw_seeds) >= n_orders, f"Fewer than {n_orders} certification seeds for {h}")
        seeds = tuple(raw_seeds[:n_orders])
        _require(
            len(seeds) == n_orders and len(set(seeds)) == n_orders,
            f"Expected {n_orders} distinct certification seeds for {h}",
        )
        task = task_loader(root, h, adapter=adapter)
        _require(task.metadata.get("track") == "A", f"History track mismatch: {h}")
        outcomes = []
        for k, native_seed in enumerate(seeds):
            score_paths.extend(f"scores/{h}/o{k}/w{w.world_id}.json" for w in task.pool)
            outcomes.append({w.world_id: {a: archive(h, w.world_id, a, native_seed) for a in task.actions}
                             for w in task.pool})
        history = _history(task, bank, seeds, outcomes, row.get("verification") or {})
        pooled = history.classification
        _require(pooled["regime"] == labels[h]["regime"], f"Recomputed regime differs from bank: {h}")
        for key in ("coverage_profile", "map_trap"):
            if key in labels[h]:
                _require(pooled[key] == labels[h][key], f"Changed {h}/{key}")
        if "seed_agreement_rate" in labels[h]:
            _require(
                abs(pooled["seed_agreement_rate"] - labels[h]["seed_agreement_rate"]) <= 1e-12,
                f"Changed {h}/seed_agreement_rate",
            )
        histories.append(history)
    _exact_score_inventory(root, score_paths)
    manifest = {
        "path": str(root),
        "scene_id": adapter.scene_id,
        "certification_orders": n_orders,
        "formal_benchmark_allowed": release["formal_benchmark_allowed"],
        "final_evaluation_used": evidence["track_a"]["final_evaluation_used"],
        "release_sha256": sha(release_file),
        "registration_sha256": sha(reg_file),
        "evaluation_sha256": sha(eval_file),
        "score_manifest_sha256": digest(release["score_sha256"]),
    }
    return histories, manifest


def _indices(value):
    return (value,) if isinstance(value, int) else tuple(value)


def _tag(indices):
    return "+".join(f"o{i}" for i in _indices(indices))


def _splits(n_orders, protocol, ordered=False):
    if protocol == "m3":
        yield from permutations(range(n_orders), 3)
        return
    _require(protocol == "m5" and n_orders >= 5, "m5 requires at least five orders")
    for subset in combinations(range(n_orders), 5):
        for s in subset:
            for pair in combinations([i for i in subset if i != s], 2):
                confirm = tuple(sorted(set(subset) - {s, *pair}))
                if (s + sum(pair)) % 2:
                    confirm = confirm[::-1]
                yield s, confirm, pair
                if ordered:
                    yield s, confirm[::-1], pair


def _fold_label(s, confirm, evaluation):
    return f"o{s}_{_tag(confirm)}->{_tag(evaluation)}"


def _eval_regime(history, indices):
    orders = _indices(indices)
    if len(orders) == 1:
        return history.per_order_classifications[orders[0]]["regime"]
    task = history.task
    seeds = tuple(history.native_seeds[i] for i in orders)
    panels = {history.native_seeds[i]: _order_panel(history.outcomes[i]) for i in orders}
    panel = {w.world_id: {a: {s: panels[s][w.world_id][a] for s in seeds}
                          for a in task.actions} for w in task.pool}
    return classify_history_v2(panel, task.actions, task.hurdles, task.centre.world_id,
                               history.verification or {}, seeds, task.tau_cond)["regime"]


def _winners(history):
    task = history.task
    pooled = {}
    for w in task.pool:
        arms = pooled[w.world_id] = {}
        for a in task.actions:
            rows = [order[w.world_id][a] for order in history.outcomes]
            arms[a] = BranchOutcome(max(r.margin for r in rows), mean(r.J for r in rows),
                                    all(r.effective for r in rows))
    choice = select_minimax_regret(task, pooled)
    average = min(choice.universal_actions, key=lambda a: mean(r[a].J for r in pooled.values()), default=None)
    return dict(minimax_regret_action=choice.minimax_action, equal_weight_mean_action=average,
                minimax_vs_mean_split=choice.minimax_action != average)


class MultiOrderReplay:
    """Only registered online orders can reach the archive backend."""

    def __init__(self, history, search_order_idx, confirm_order_indices=None, eval_order_indices=None,
                 *, confirm_order_idx=None, eval_order_idx=None):
        n = len(history.native_seeds)
        self.confirm_order_indices = c = _indices(confirm_order_idx if confirm_order_indices is None else confirm_order_indices)
        self.eval_order_indices = e = _indices(eval_order_idx if eval_order_indices is None else eval_order_indices)
        indices = (search_order_idx, *c, *e)
        _require(c and e and all(type(i) is int and 0 <= i < n for i in indices)
                 and len(set(indices)) == len(indices) and len(set(history.native_seeds)) == n,
                 f"Require pairwise distinct order indices in 0..{n-1}, got {indices}")
        self.history = history
        self.search_order_idx = search_order_idx
        self.confirm_order_idx, self.eval_order_idx = c[0], e[0]
        self.search_seed = history.native_seeds[search_order_idx]
        self.confirm_seeds = tuple(history.native_seeds[i] for i in c)
        self.eval_seeds = tuple(history.native_seeds[i] for i in e)
        self.confirm_seed, self.eval_seed = self.confirm_seeds[0], self.eval_seeds[0]
        self._seed_to_order = {history.native_seeds[i]: i for i in (search_order_idx, *c)}
        self.calls = []

    def fold_task(self, budget):
        return replace(
            self.history.task_for_order(self.search_order_idx),
            budget=budget,
            search_seeds=(self.search_seed, *self.confirm_seeds),
            certification_seeds=self.eval_seeds,
        )

    def __call__(self, history_id, world_id, action, seed):
        if history_id != self.history.task.history_id or type(seed) is not int or seed not in self._seed_to_order:
            raise KeyError((history_id, world_id, action, seed))
        order_idx = self._seed_to_order[seed]
        outcome = self.history.outcomes[order_idx][world_id][action]
        self.calls.append((world_id, action, seed))
        return outcome

    def audit(self, result):
        split = result.diagnostics.get("split")
        reported = split.get("confirmation", ()) if isinstance(split, Mapping) else getattr(split, "confirmation", ())
        confirm_seeds = tuple(result.diagnostics.get("confirmation_seeds", reported))
        search_q = sum(s == self.search_seed for _, _, s in self.calls)
        confirm_q = sum(s in self.confirm_seeds for _, _, s in self.calls)
        eval_leaks = sum(s in self.eval_seeds for _, _, s in self.calls)
        _require(eval_leaks == 0, "Evaluation order leaked into online replay")
        cells = defaultdict(set)
        for w, a, seed in self.calls:
            cells[w, a].add(seed)
        unique_cells = len(cells)
        replicated_cells = sum(len(seeds) >= 2 for seeds in cells.values())
        if confirm_seeds:
            if "search_queries" in result.diagnostics:
                split_at = int(result.diagnostics["search_queries"])
                phase1 = self.calls[:split_at]
                phase2 = self.calls[split_at:]
            else:
                first = next((i for i, c in enumerate(self.calls) if c[2] in confirm_seeds), len(self.calls))
                phase1, phase2 = self.calls[:first], self.calls[first:]
            confirmation_independent = (
                all(s not in confirm_seeds for _, _, s in phase1)
                and all(s in confirm_seeds for _, _, s in phase2)
                and set(confirm_seeds) <= set(self.confirm_seeds)
            )
        else:
            confirmation_independent = None
        return {
            "charged_queries": len(self.calls),
            "search_order_queries": search_q,
            "confirm_order_queries": confirm_q,
            "unique_o0_cells": unique_cells,
            "unique_cells_queried": unique_cells,
            "replicated_cells": replicated_cells,
            "confirmation_independent": confirmation_independent,
            "eval_order_leaks": eval_leaks,
            "paid_keys": list(self.calls),
        }


def _evaluate_fold_decision(history, eval_order_indices, fold_label, result=None, replay_audit=None, *,
                            regime_override=None, eval_regime=None):
    task = history.task
    orders = _indices(eval_order_indices)
    pair_regime = eval_regime or _eval_regime(history, orders)
    regime = regime_override if regime_override is not None else history.classification["regime"]
    scores = []
    for e in orders:
        outcomes, facts = history.outcomes[e], history.facts[e]
        for w, arms in outcomes.items():
            d = result or _oracle(task, arms)
            s = score_task_v2(
                facts[w], d.action, regime, None, d.certified_baseline, d.alert,
                task.epsilon_loss, task.hurdles, d.queries_used, d.first_counterexample, d.wall_s,
                track=history.track,
            )
            scores.append(
                {k: s[k] for k in ("assigned", "effective", "active_spatial_failure", "pure_service_loss",
                                   "adverse", "spatial_failure", "hit", "wes_pct", "wes_lower_bound_pct",
                                   "gain", "baseline_cost", "regret", "npr_pct", "empty_feasible")}
                | {"eval_order": f"o{e}", "world_id": w, "action": d.action, "alert": d.alert, "certified_baseline": d.certified_baseline}
            )
    centres = [s for s in scores if s["world_id"] == task.centre.world_id]
    return {
        "id": task.history_id,
        "fold": fold_label,
        "eval_order": _tag(orders), "eval_order_indices": orders,
        "track": history.track,
        "bank": history.bank,
        "regime": regime,
        "eval_order_regime": pair_regime,
        "decision": _json(result),
        "audit": replay_audit,
        "certified_baseline_refuted_in_eval_order": (
            result.certified_baseline and any(not row["u0"].safe for e in orders for row in history.outcomes[e].values())
        ) if result else None,
        "certified_baseline_refuted_in_pool": (
            result.certified_baseline and any(
                not row["u0"].safe for ord_out in history.outcomes for row in ord_out.values()
            )
        ) if result else None,
        "world_scores": scores,
        "centre_score": centres[0], "centre_scores": centres,
    }


def _calibration_history(history, held_out):
    # A shared grid point with the same seed is the same native input even
    # under a different history ID. Exclude it from both calibration methods.
    held_points = {w.feature_vector for w in held_out.task.pool}
    keep = {w.world_id for w in history.task.pool if w.feature_vector not in held_points}
    tasks = tuple(replace(t, metadata={**t.metadata, "split": "calibration"})
                  for t in history.order_tasks or (history.task,))
    outcomes = tuple({w: row for w, row in order.items() if w in keep} for order in history.outcomes)
    return replace(history, task=tasks[0], order_tasks=tasks if history.order_tasks else (), outcomes=outcomes)


def _calibrate_b1_multi_order(adapter, train_histories, online_order_indices):
    records = [
        FeedbackCalibrationRecord(h.task_for_order(idx), "u0", arms)
        for h in train_histories
        for idx in online_order_indices
        for arms in h.outcomes[idx].values()
    ]
    return fit_b1_calibration(adapter, records)


def _train_b5_multi_order(train_histories, online_order_indices, checkpoint, adapter):
    rng = Random(2026)
    streams = []
    for h in train_histories:
        for idx in online_order_indices:
            wids = list(h.outcomes[idx])
            rng.shuffle(wids)
            streams.append((h, idx, wids))
    max_len = max((len(wids) for _, _, wids in streams), default=0)
    records = (
        DeepEnsCalibrationRecord(h.task_for_order(idx), w, a, h.native_seeds[idx], h.outcomes[idx][w][a])
        for i in range(max_len)
        for h, idx, wids in streams if i < len(wids)
        for w in (wids[i],)
        for a in h.task.actions
    )
    runtime = train_b5_deep_ensemble(records, checkpoint, adapter=adapter)
    _require(
        set(runtime["calibration_histories"]) == {h.task.history_id for h in train_histories},
        "DeepEns multi-order training excluded a calibration history",
    )
    return {k: v for k, v in runtime.items() if k != "checkpoint"}


def _macro_fidelity_multi_order(histories, adapter):
    rows = []
    for h in histories:
        for w in h.task.pool:
            for a in h.task.actions:
                pred = adapter.predict_macro(h.task, w, a)
                for k, order_outcomes in enumerate(h.outcomes):
                    sealed = order_outcomes[w.world_id][a]
                    worst = h.facts[k][w.world_id][a].safety.worst
                    rows.append({
                        "history": h.task.history_id,
                        "order": f"o{k}",
                        "track": h.track,
                        "bank": h.bank,
                        "world": w.world_id,
                        "action": a,
                        "native_margin": sealed.margin,
                        "native_J": sealed.J,
                        "predicted_margin": pred.margin,
                        "predicted_J": pred.J,
                        "dominant_native_failure": f"{worst.location}::{worst.unit}" if worst else None,
                    })
    by_action = defaultdict(list)
    for row in rows:
        by_action[row["action"]].append(row)
    return {
        "overall": fidelity(rows),
        "by_action": {a: fidelity(v) for a, v in by_action.items()},
    }


def _confirmation_audit(method_rows, history_by_id):
    stats = {}
    for key, rows in method_rows.items():
        base_name = key.split("@", 1)[0]
        if base_name not in CONFIRM_METHODS:
            continue
        counts = {
            "total_checks": 0,
            "intervention_checks": 0,
            "baseline_checks": 0,
            "passed_checks": 0,
            "rejected_checks": 0,
            "rejected_observed_violation": 0,
            "true_safety_catches": 0,
            "safe_in_eval_rejections": 0,
            "confirmed_safe_in_eval": 0,
            "missed_unsafe_after_confirm": 0,
            "independent_runs": 0,
            "total_runs": len(rows),
        }
        for row in rows:
            if row["audit"] and row["audit"]["confirmation_independent"] is True:
                counts["independent_runs"] += 1
            checks = (row["decision"].get("diagnostics") or {}).get("confirmation_checks", ())
            h = history_by_id[row["id"]]
            orders = row["eval_order_indices"]
            for chk in checks:
                counts["total_checks"] += 1
                if chk["action"] == "u0":
                    counts["baseline_checks"] += 1
                else:
                    counts["intervention_checks"] += 1
                unsafe = [not h.outcomes[e][chk["world"]][chk["action"]].safe for e in orders]
                eval_safe = not any(unsafe)
                chk.update(eval_safe=eval_safe, eval_unsafe_rate=mean(unsafe))
                if chk["passed"]:
                    counts["passed_checks"] += 1
                    if eval_safe:
                        counts["confirmed_safe_in_eval"] += 1
                    else:
                        counts["missed_unsafe_after_confirm"] += 1
                else:
                    counts["rejected_checks"] += 1
                    if chk.get("observed_violation"):
                        counts["rejected_observed_violation"] += 1
                    if not eval_safe:
                        counts["true_safety_catches"] += 1
                    else:
                        counts["safe_in_eval_rejections"] += 1
        counts["catch_precision_on_eval_unsafe"] = _ratio(
            counts["true_safety_catches"], counts["rejected_checks"],
        )
        counts["post_confirm_eval_safe_rate"] = _ratio(
            counts["confirmed_safe_in_eval"], counts["passed_checks"],
        )
        stats[key] = counts
    return stats


def _ablation_isolation(method_results, budgets):
    pairs = (
        ("physics_base", "Ours", "Ours-noPhys"),
        ("confirmation", "Ours", "Ours-noConfirm"),
        ("boundary_ocba_2order", "Ours-noConfirm", "Ours-noConfirm-noOCBA"),
    )
    if any(k.startswith("Ours-v2.2@") for k in method_results):
        pairs = tuple((label, "Ours-v2.2", other) for label, other in (
            ("legacy", "Ours"), ("constant", "Ours-v2.2-const"), ("utilization", "Ours-v2.2-util"),
            ("conflict", "Ours-v2.2-conflict")))
    if any(k.startswith("Ours-v2.2-depth@") for k in method_results):
        pairs += (("depth_vs_breadth", "Ours-v2.2", "Ours-v2.2-depth"),)
    out = {}
    if any(k.startswith("Ours-v3@") for k in method_results):
        pairs += tuple((label, "Ours-v3", label) for label, _, _ in V3_SPECS[1:]
                       if any(k.startswith(label+"@") for k in method_results))
    for label, lhs_base, rhs_base in pairs:
        rows = {}
        for b in budgets:
            lhs_k, rhs_k = f"{lhs_base}@{b}", f"{rhs_base}@{b}"
            lhs_s = method_results[lhs_k]["summary"]["uniform"]
            rhs_s = method_results[rhs_k]["summary"]["uniform"]
            lhs_rep = mean(r["audit"]["replicated_cells"] for r in method_results[lhs_k]["decisions"])
            rhs_rep = mean(r["audit"]["replicated_cells"] for r in method_results[rhs_k]["decisions"])
            rows[str(b)] = {
                "lhs": lhs_k,
                "rhs": rhs_k,
                "lhs_AIAR": lhs_s["AIAR"],
                "rhs_AIAR": rhs_s["AIAR"],
                "delta_AIAR": lhs_s["AIAR"] - rhs_s["AIAR"],
                "lhs_SVR": lhs_s["SVR"],
                "rhs_SVR": rhs_s["SVR"],
                "delta_SVR": lhs_s["SVR"] - rhs_s["SVR"],
                "lhs_net_saving": lhs_s["net_saving"],
                "rhs_net_saving": rhs_s["net_saving"],
                "delta_net_saving": lhs_s["net_saving"] - rhs_s["net_saving"],
                "lhs_queries_mean": lhs_s["queries_used_mean"],
                "rhs_queries_mean": rhs_s["queries_used_mean"],
                "lhs_replicated_cells_mean": lhs_rep,
                "rhs_replicated_cells_mean": rhs_rep,
                "lhs_refuted_u0_eval": sum(
                    r["certified_baseline_refuted_in_eval_order"] is True
                    for r in method_results[lhs_k]["decisions"]
                ),
                "rhs_refuted_u0_eval": sum(
                    r["certified_baseline_refuted_in_eval_order"] is True
                    for r in method_results[rhs_k]["decisions"]
                ),
            }
        out[label] = rows
    return out


def _per_history_stability(histories, method_results, budgets):
    focus = ["u0", "B1", "B2"] + [
        f"{m}@{budgets[-1]}" for m in ("B3", "B4", "B5", "B6", "B7", "Ours", "Ours-noPhys", "Ours-noConfirm")
    ]
    if any(k.startswith(("Ours-v2.2@", "Ours-v3@")) for k in method_results):
        focus = [k for k in method_results if k != "Oracle"]
    out = {}
    for h in histories:
        hid = h.task.history_id
        out[hid] = {}
        for key in focus:
            if key not in method_results:
                continue
            rows = [r for r in method_results[key]["decisions"] if r["id"] == hid]
            counts = Counter(
                f"{r['decision']['action']}"
                + ("!" if r["decision"]["alert"] else "")
                + ("*" if r["decision"]["certified_baseline"] else "")
                + ("(II)" if r["decision"]["conditional_thresholds"] is not None else "")
                for r in rows
            )
            out[hid][key] = dict(counts.most_common())
    return out


class _PublicMacroCache:
    """Reuse deterministic public physics only for identical fold inputs."""
    def __init__(self, adapter):
        self.adapter = adapter
        self.cache = {}
        for name in ("scene_id", "actions", "hurdles", "feature_names", "feature_bounds",
                     "extract_feedback_signals", "build_verification_rule"):
            setattr(self, name, getattr(adapter, name))

    def __getattr__(self, name):
        return getattr(self.adapter, name)

    def predict_macro(self, task, world, action):
        # Fold task replacements share the original public pool and observation.
        key = task.history_id, id(task.observation), world.world_id, action
        if key not in self.cache:
            self.cache[key] = self.adapter.predict_macro(task, world, action)
        return self.cache[key]


def _bank_adapter(bank_root, adapter):
    if (Path(bank_root) / "track_a_evaluation.json").is_file():
        if adapter is None or adapter.scene_id == "fuzimiao_qinhuai_b3":
            from ..methods.assessment.paper_b_v2.adapters.fuzimiao import FuzimiaoSceneAdapter
            return FuzimiaoSceneAdapter(getattr(adapter, "workspace", None), scene_id=FUZIMIAO_TRACK_A)
        _require(adapter.scene_id == FUZIMIAO_TRACK_A, "Incompatible Track A adapter")
    _require(adapter is not None, "Missing multi-order scene adapter")
    return adapter


def load_bank(bank_root, adapter=None, *, task_loader=None, bank_label=None):
    adapter = _bank_adapter(bank_root, adapter)
    if adapter.scene_id == FUZIMIAO_TRACK_A:
        return load_fuzimiao_track_a_multi_order_bank(bank_root, adapter, bank=bank_label)
    if adapter.scene_id == "bund_v2041_crossing_r3b":
        histories, manifest = load_bund_multi_order_bank(bank_root, adapter, bank=bank_label)
    elif adapter.scene_id == "lkf_mode_b_v3":
        histories, manifest = load_lkf_multi_order_bank(bank_root, adapter, bank=bank_label)
    elif adapter.scene_id == "fuzimiao_qinhuai_b3" or (Path(bank_root) / "probe_plan.json").is_file():
        histories, manifest = load_fuzimiao_multi_order_bank(bank_root, adapter, bank=bank_label)
    else:
        histories, manifest = load_multi_order_bank(bank_root, adapter, task_loader=task_loader, bank=bank_label)
    return histories, manifest


def run_multi_order(bank_root, adapter, *, task_loader=None, budgets=DEFAULT_MULTI_BUDGETS,
                    b5_workers=4, b5_trainer=None, registry=None, bank_label="multi-order", progress=None,
                    enable_b5=True, include_v22=False, include_v3=False, obs_model=None, protocol: str = "auto", m5_ordered_confirm=False):
    adapter = _bank_adapter(bank_root, adapter)
    histories, manifest = load_bank(bank_root, adapter, task_loader=task_loader, bank_label=bank_label)
    return run_multi_order_evaluation(histories, adapter, manifest=manifest, budgets=budgets,
                                      b5_workers=b5_workers, b5_trainer=b5_trainer, registry=registry,
                                      progress=progress, enable_b5=enable_b5, include_v22=include_v22, include_v3=include_v3,
                                      obs_model=obs_model, protocol=protocol, m5_ordered_confirm=m5_ordered_confirm)


def run_multi_order_evaluation(histories, adapter, *, manifest=None, budgets=DEFAULT_MULTI_BUDGETS,
                               b5_workers=4, b5_trainer=None, registry=None, progress=None, enable_b5=True,
                               include_v22=False, include_v3=False, obs_model=None, protocol: str = "auto", m5_ordered_confirm=False):
    """Replay isolated search, confirmation and held-out orders for each history."""
    t0 = perf_counter()
    notify = progress or (lambda _: None)
    budgets = tuple(int(b) for b in budgets)
    _require(budgets and all(b > 0 for b in budgets), "Budgets must be positive integers")
    _require(type(b5_workers) is int and b5_workers >= 1, "b5_workers must be positive")
    _require(histories, "Empty bank")
    cross_history = len(histories) >= 2
    enable_b5 = enable_b5 and cross_history
    bank_label = histories[0].bank
    manifest = manifest or dict(scene_id=adapter.scene_id, certification_orders=len(histories[0].native_seeds),
                                formal_benchmark_allowed=False)
    n_orders = manifest["certification_orders"]
    _require(n_orders >= 3 and len({h.track for h in histories}) == 1
             and len({h.task.history_id for h in histories}) == len(histories)
             and all(h.task.scene_id == adapter.scene_id and len(h.native_seeds) == n_orders
                     and h.bank == bank_label for h in histories), "Mixed multi-order banks or tracks")
    if protocol == "auto":
        protocol = "m5" if n_orders >= 5 else "m3"
    triples = tuple(_splits(n_orders, protocol, m5_ordered_confirm))
    use_b1 = cross_history and (not include_v22 or protocol == "m5")
    use_b2 = not include_v22 or protocol == "m5" or not cross_history
    specs = V22_SPECS if include_v22 else ABLATION_SPECS
    if include_v22 and protocol == "m5":
        specs = tuple((label, method, dict(options, confirmation_reps=2))
                      for label, method, options in specs)
        specs += (("Ours-v2.2-depth", "Ours-v2.2", dict(specs[-1][2], confirmation_mode="depth")),)
    if include_v3:
        specs += V3_SPECS if protocol == "m5" else V3_SPECS[:-1]
    notify(
        f"Verified {bank_label}: {len(histories)} histories x {n_orders} orders "
        f"({len(triples)} strict 3-way folds/history)"
    )

    calibrated = "/".join((["B1"] if use_b1 else []) + (["B5"] if enable_b5 else []))
    evaluator = ExecutedPolicyEvaluator(adapter, obs_model)
    trainer = b5_trainer or _train_b5_multi_order
    reuse_worker = include_v22 and enable_b5 and registry is None and b5_trainer is None
    registry = registry if registry is not None else builtin_method_registry(include_v22=include_v22, include_v3=include_v3)
    replay_adapter = _PublicMacroCache(adapter) if include_v22 or include_v3 else adapter
    panels = defaultdict(list)
    training_receipts = {}

    with ExitStack() as stack, tempfile.TemporaryDirectory(prefix="paper-b-v2-multi-order-") as temporary, ThreadPoolExecutor(
        max_workers=b5_workers
    ) as workers:
        # Train one leak-free B5 model and one B1 fit per (history, eval_order_idx),
        # strictly using OTHER histories and online orders k != eval_order_idx.
        b1_fits = {}
        b5_models = {}
        b5_futures = {}
        for eval_idx in sorted({c for _, _, c in triples}) if cross_history else ():
            online_indices = tuple(k for k in range(n_orders) if k not in _indices(eval_idx))
            for h in histories:
                train_histories = [other for other in histories if other is not h]
                key = (h.task.history_id, eval_idx)
                if h.track == "B":
                    train_histories = [_calibration_history(other, h) for other in train_histories]
                if use_b1:
                    b1_fits[key] = _calibrate_b1_multi_order(adapter, train_histories, online_indices)
                    _require(h.task.history_id not in b1_fits[key].history_ids,
                             f"B1 train/test history overlap: {key}")
                if not enable_b5:
                    continue
                ckpt = Path(temporary) / f"b5-{h.task.history_id}-eval-{_tag(eval_idx)}.pt"
                b5_models[key] = ckpt
                b5_futures[key] = workers.submit(trainer, train_histories, online_indices, ckpt, adapter)

        for key, fut in b5_futures.items():
            hid, eval_idx = key
            receipt = fut.result()
            training_receipts[f"{hid}::eval_{_tag(eval_idx)}"] = receipt
        if calibrated:
            notify(f"Calibrated {max(len(b1_fits), len(b5_models))} leak-free {calibrated} (history, eval_order) folds")

        b5_session = stack.enter_context(_AlphaposeWorker()) if reuse_worker else None

        def run_one(method_label, base_method, h, backend, eval_idx, fold_label, budget, **settings):
            task = backend.fold_task(budget)
            if base_method == "B5" and b5_session is not None:
                settings["replay_worker"] = b5_session
            result = registry.run_method(METHODS[base_method], task, replay_adapter, backend, **settings)
            audit = backend.audit(result)
            _require(audit["charged_queries"] == result.queries_used, "Replay lookup count disagrees with ledger")
            _require(audit["eval_order_leaks"] == 0, "Eval order leaked into online query backend")
            panels[method_label].append(evaluator.evaluate(h, eval_idx, fold_label, result, audit))

        for a_idx, b_idx, c_idx in triples:
            fold_label = _fold_label(a_idx, b_idx, c_idx)
            for h in histories:
                # Held-out unranked Oracle on eval_order = c_idx
                panels["Oracle"].append(evaluator.evaluate(h, c_idx, fold_label))
                # Zero-budget baselines
                zero = [("u0", {})]
                if use_b1:
                    zero.append(("B1", {"calibration": b1_fits[h.task.history_id, c_idx]}))
                if use_b2:
                    zero.append(("B2", {}))
                for m, extra in zero:
                    backend = MultiOrderReplay(h, a_idx, b_idx, c_idx)
                    run_one(m, m, h, backend, c_idx, fold_label, 0, **extra)
                # Budgeted baselines + Ours + key ablations
                ckpt = b5_models.get((h.task.history_id, c_idx))
                for budget in budgets:
                    for m, extra in (
                        ("B3", {}),
                        ("B4", {}),
                        ("B5", {"checkpoint": ckpt}),
                        ("B6", {}),
                        ("B7", {}),
                        ("Ours", {}),
                    ):
                        if m == "B5" and not enable_b5:
                            continue
                        backend = MultiOrderReplay(h, a_idx, b_idx, c_idx)
                        run_one(f"{m}@{budget}", m, h, backend, c_idx, fold_label, budget, **extra)
                    for abl_name, base_m, extra in specs:
                        if include_v22 or base_m == "Ours-v3":
                            extra = {**extra, "obs_model": obs_model}
                        backend = MultiOrderReplay(h, a_idx, b_idx, c_idx)
                        run_one(f"{abl_name}@{budget}", base_m, h, backend, c_idx, fold_label, budget, **extra)
            notify(f"Finished fold {fold_label}")

    history_by_id = {h.task.history_id: h for h in histories}
    method_results = {}
    for key, rows in panels.items():
        # The retained cell scores are regime-independent. Only the masks
        # used by summarize_replay change when conditioning on held-out labels.
        eval_rows = [dict(r, regime=r["eval_order_regime"]) for r in rows]
        method_results[key] = {
            "ranked": key != "Oracle",
            "decisions": rows,
            "conditional_policy": evaluator.summarize(rows),
            "conditional_policy_pooled_regime": evaluator.summarize(rows, "regime"),
            "rejection_counts": {
                reason: sum((r["decision"] or {}).get("diagnostics", {}).get(
                    "rejection_counts", {}).get(reason, 0) for r in rows) for reason in REASONS
            },
            "rejection_instrumented": any("rejection_counts" in (r["decision"] or {}).get("diagnostics", {})
                                          for r in rows),
            "resolution_status_counts": {
                status: sum((r["decision"] or {}).get("diagnostics", {}).get("resolution_status") == status
                            for r in rows)
                for status in RESOLUTION_STATUSES
            } if any("resolution_status" in (r["decision"] or {}).get("diagnostics", {}) for r in rows) else None,
            "summary": {view: summarize_replay(rows, view) for view in ("uniform", "centre", "worst")},
            "summary_by_eval_order_regime": {
                view: summarize_replay(eval_rows, view) for view in ("uniform", "centre", "worst")
            },
            "mean_replicated_cells": mean(r["audit"]["replicated_cells"] for r in rows) if key != "Oracle" else None,
            "refuted_u0_in_eval_order": sum(
                r["certified_baseline_refuted_in_eval_order"] is True for r in rows
            ) if key != "Oracle" else None,
            "refuted_u0_in_pool": sum(
                r["certified_baseline_refuted_in_pool"] is True for r in rows
            ) if key != "Oracle" else None,
        }

    history_descriptions = [
        {
            "history_id": h.task.history_id,
            "split": h.task.metadata.get("split"),
            "worlds": len(h.task.pool),
            "centre": h.task.centre.world_id,
            "native_seeds": list(h.native_seeds),
            **_winners(h),
            "pooled_regime": h.classification["regime"],
            "regime_by_order": {f"o{k}": c["regime"] for k, c in enumerate(h.per_order_classifications)},
            "seed_agreement_rate": h.classification["seed_agreement_rate"],
            "seed_boundary": h.classification["seed_boundary"],
            "map_trap": h.classification["map_trap"],
            "stochasticity": h.stochasticity,
        }
        for h in histories
    ]

    total_branches = sum(len(h.task.pool) * len(h.task.actions) * len(h.native_seeds) for h in histories)
    source_root = Path(__file__).resolve().parents[1]
    source_files = (
        Path(__file__).resolve(),
        source_root / "analysis/paper_b_v2_diagnostic.py",
        source_root / "analysis/facility_exceedance.py",
        source_root / "evaluation/open_scene_metrics.py",
        source_root / "evaluation/urban_oracle_v2.py",
        *sorted((source_root / "methods/assessment/paper_b_v2").rglob("*.py")),
    )
    return {
        "schema": 1,
        "protocol": protocol, "cross_history_calibration_available": cross_history,
        **({"include_v3": True} if include_v3 else {}),
        "include_v22": include_v22, "enable_b5": enable_b5, "track": histories[0].track,
        "observation_model": _json(obs_model),
        "audit_kind": "paper_b_v2_multi_order_replay",
        "native_simulations_launched": 0,
        "elapsed_s": perf_counter() - t0,
        "banner": (
            f"只读 {n_orders} 次序留一交叉验证回放（{len(histories)} 段历史 × {len(triples)} 组三向次序划分"
            f" = {len(histories) * len(triples)} 个评估折；formal_benchmark_allowed={manifest['formal_benchmark_allowed']}），"
            "非论文 B 第 5.2–5.6 节五次序正式留出集结果。每折隔离搜索、确认与评审次序。"
            + ("M=5 每折采用 1 搜索、2 确认、2 评审。" if protocol == "m5" else "")
            + ("单历史库省略跨历史标定的 B1/B5。" if not cross_history else "")
            + (f"{calibrated} 仅在其余历史的在线次序（排除全部评审次序）上标定/训练。" if calibrated else "")
            + (f" 轨道 {histories[0].track}，开发集诊断。次序排列为同一历史内的重复测量。" if include_v22 else "")
        ),
        "manifest": manifest,
        "budgets": list(budgets),
        "folds": [_fold_label(*split) for split in triples],
        "branch_count": total_branches,
        "regimes": {r: sum(h.classification["regime"] == r for h in histories) for r in REGIMES},
        "histories": history_descriptions,
        "macro_fidelity": _macro_fidelity_multi_order(histories, adapter),
        "training": training_receipts,
        "method_results": method_results,
        "confirmation_audit": _confirmation_audit(panels, history_by_id),
        "ablation_isolation": _ablation_isolation(method_results, budgets),
        "per_history_stability": _per_history_stability(histories, method_results, budgets),
        "source_sha256": {f.relative_to(source_root).as_posix(): sha(f) for f in source_files},
    }


def render_multi_order(data):
    """Render concise Chinese Markdown report for a sealed multi-order bank."""
    m = data["manifest"]
    histories = data["histories"]
    budgets = data["budgets"]
    results = data["method_results"]
    regimes = "、".join(f"{r}={data['regimes'][r]}" for r in REGIMES if data["regimes"][r])

    lines = [
        f"# 论文 B 多次序原生验证与 Ours 对比评估（{m['scene_id']}）",
        "",
        data["banner"],
        "",
        f"- **原生仿真新启动**：`{data['native_simulations_launched']}` 次（纯只读回放）",
        f"- **样本规模**：{len(histories)} 段历史 × {m['certification_orders']} 个独立随机次序 = **{data['branch_count']:,}** 个原生分支；"
        f"三向划分共 **{len(data['folds'])} 折/历史**（合计 **{len(histories) * len(data['folds'])} 个任务折**）",
        f"- **合并工况分布**：{regimes}",
        "",
        "## 1. 原生多次序库随机性与工况审计",
        "",
        _table(
            ("历史", "合并工况", "逐次序工况", "跨次序格一致率", "边界翻转数", "u0 安全率", "最优救援动作安全率"),
            (
                (
                    h["history_id"],
                    h["pooled_regime"],
                    "/".join(f"{k}:{v}" for k, v in h["regime_by_order"].items()),
                    f"{_pct(h['stochasticity']['cross_order_agreement_rate'])}%",
                    h["stochasticity"]["boundary_flip_count"],
                    f"{h['stochasticity']['by_action']['u0']['safe']}/{h['stochasticity']['by_action']['u0']['total']} "
                    f"({_pct(h['stochasticity']['by_action']['u0']['safe_rate'])}%)",
                    max(
                        (
                            (a, info["safe_rate"], f"{a}: {info['safe']}/{info['total']} ({_pct(info['safe_rate'])}%)")
                            for a, info in h["stochasticity"]["by_action"].items() if a != "u0"
                        ),
                        key=lambda item: (item[1] if item[1] is not None else -1.0),
                    )[2],
                )
                for h in histories
            ),
        ),
        "",
    ]

    for h in histories:
        if not h.get("minimax_vs_mean_split"):
            continue
        winners = h["minimax_regret_action"], h["equal_weight_mean_action"]
        shares = []
        for name, entry in results.items():
            choices = [r["decision"]["action"] for r in entry["decisions"]
                       if r["id"] == h["history_id"] and r["decision"]]
            if choices:
                shares.append((name, *(_pct(choices.count(a)/len(choices)) for a in winners)))
        lines.extend([f"### {h['history_id']} 最小最大遗憾与等权均值的选择分歧", "",
                      _table(("方法", f"最小最大遗憾 {winners[0]} (%)", f"等权均值 {winners[1]} (%)"), shares), ""])

    mf = data["macro_fidelity"]["overall"]
    if mf:
        lines.extend([
            f"**宏观代理（B2）全库连续余量保真**（{mf['n']} 分支）："
            f"Pearson = `{_num(mf['margin']['pearson'], 4)}`，"
            f"Spearman = `{_num(mf['margin']['spearman'], 4)}`，"
            f"越限漏报率（假安全）= `{_pct(mf['false_safe_rate'])}%` "
            f"（{mf['FP_false_safe']}/{mf['FP_false_safe'] + mf['TN_unsafe']}），"
            f"成本平均偏差 = `{_num(mf['J']['bias_prediction_minus_native'])}`。",
            "",
        ])

    lines.append("## 2. 严格三向种子隔离对照表（搜索 · 确认 · 未见评审）")
    lines.append("")
    for i, budget in enumerate(budgets):
        order = (["u0", "B1", "B2"] if i == 0 else []) + [
            f"{name}@{budget}"
            for name in ("B3", "B4", "B5", "B6", "B7", "Ours", "Ours-noPhys", "Ours-noConfirm", "Ours-noConfirm-noOCBA")
        ] + (["Oracle"] if i == 0 else [])
        if data.get("include_v22") or data.get("include_v3"):
            order = [k for k in results if k.endswith(f"@{budget}") or (i == 0 and "@" not in k)]
        lines.extend([
            f"### B_sim = {budget}" + ("（后续档位沿用此表零预算参照与未见次序 Oracle）" if i == 0 else ""),
            "",
            _table(
                ("方法", "AIAR", "SVR", "SEAR", "0 认证", "Rec IV-a", "Alert IV-b", "FAR",
                 "净节省", "Regret", "QFC 检出 · 均值", "查询均值", "跨次序复测格", "未见次序反驳 u0"),
                (
                    (
                        k,
                        _pct(s["AIAR"]),
                        _pct(s["SVR"]),
                        *(_pct(s[metric]["rate"]) for metric in (
                            "SEAR", "certified_u0_on_0", "Rec_IVa", "Alert_IVb", "FAR_0_I_III"
                        )),
                        _num(s["net_saving"]),
                        _num(s["Regret"]),
                        "NA" if s["QFC_detected"] is None else
                        f"{s['QFC_detected']}/{s['histories']} · {_num(s['QFC_mean_if_detected'])}",
                        _num(s["queries_used_mean"]),
                        _num(results[k]["mean_replicated_cells"]),
                        "NA" if results[k]["refuted_u0_in_eval_order"] is None
                        else results[k]["refuted_u0_in_eval_order"],
                    )
                    for k in order if k in results
                    for s in (results[k]["summary"]["uniform"],)
                ),
            ),
            "",
        ])

    lines.extend([
        "## 3. 独立确认拦截审计与核心机制消融",
        "",
        "### 3.1 独立确认拦截审计（Phase 1 o_a 筛过 → Phase 2 o_b 复核 → 未见评审 检验）",
        "",
        _table(
            ("方法", "独立确认折", "总复核格", "通过格", "拦截格", "命中未见评审 越限（真拦截）",
             "未见评审 安全仍拦截", "通过后未见评审 仍越限"),
            (
                (
                    k,
                    f"{a['independent_runs']}/{a['total_runs']}",
                    a["total_checks"],
                    a["passed_checks"],
                    a["rejected_checks"],
                    a["true_safety_catches"],
                    a["safe_in_eval_rejections"],
                    a["missed_unsafe_after_confirm"],
                )
                for k, a in data["confirmation_audit"].items()
            ),
        ),
        "",
        "### 3.2 核心机制对照（物理底座 / 独立确认 / 双次序 OCBA）",
        "",
    ])
    iso_rows = []
    labels = {
        "physics_base": "物理底座（Ours vs noPhys）",
        "confirmation": "独立确认（Ours vs noConfirm）",
        "boundary_ocba_2order": "双次序 OCBA（noConfirm vs noConfirm-noOCBA）",
    }
    if data.get("include_v22"):
        labels = {k: f"v2.2 vs {k}" for k in data["ablation_isolation"]}
        lines[-2] = "### 3.2 v2.2 与旧版及各护栏组合的配对差异"
    if data.get("include_v3"):
        labels.update({k: f"v3 vs {k}" for k in data["ablation_isolation"] if k.startswith("Ours-v3")})
        lines[-2] = "### 3.2 各方法配对差异"
    for key, title in labels.items():
        for b, row in data["ablation_isolation"][key].items():
            iso_rows.append((
                title, b,
                f"{_pct(row['lhs_AIAR'])}% vs {_pct(row['rhs_AIAR'])}% ({row['delta_AIAR']*100:+.2f}pp)",
                f"{_pct(row['lhs_SVR'])}% vs {_pct(row['rhs_SVR'])}% ({row['delta_SVR']*100:+.2f}pp)",
                f"{_num(row['lhs_net_saving'])} vs {_num(row['rhs_net_saving'])}",
                f"{_num(row['lhs_replicated_cells_mean'])} vs {_num(row['rhs_replicated_cells_mean'])}",
            ))
    lines.extend([
        _table(("对照项", "B_sim", "AIAR（左 vs 右）", "SVR（左 vs 右）", "净节省", "跨次序复测格均值"), iso_rows),
        "",
    ])
    if data.get("include_v22") or data.get("include_v3"):
        lines.extend(["## 4. 逐历史稳定性（同一历史内的次序排列）", "",
                      _table(("历史", "方法", "决策次数"), (
                          (hid, k, " / ".join(f"{act}×{n}" for act, n in counts.items()))
                          for hid, methods in data["per_history_stability"].items() for k, counts in methods.items()
                      )), ""])
    else:
        lines.extend([
            f"## 4. 逐历史决策稳定性（最高预算 B_sim = {budgets[-1]}，{len(data['folds'])} 折分布）",
            "",
            _table(
                ("历史（合并工况）", "u0", "B2", f"B4@{budgets[-1]}", f"B6@{budgets[-1]}", f"B7@{budgets[-1]}",
                 f"Ours@{budgets[-1]}", f"Ours-noConfirm@{budgets[-1]}"),
                (
                    (
                        f"{h['history_id']} ({h['pooled_regime']})",
                        *(
                            "；".join(f"{act}×{cnt}" for act, cnt in stab.get(col, {}).items()) or "—"
                            for col in (
                                "u0", "B2", f"B4@{budgets[-1]}", f"B6@{budgets[-1]}", f"B7@{budgets[-1]}",
                                f"Ours@{budgets[-1]}", f"Ours-noConfirm@{budgets[-1]}",
                            )
                        ),
                    )
                    for h in histories
                    for stab in (data["per_history_stability"][h["history_id"]],)
                ),
            ),
            "",
            "注：`!` 表示触发超载告警，`*` 表示认证现状 `u0` 安全，`(II)` 表示输出条件核验阈值。",
            "",
        ])
    lines.extend(["## 5. 未见评审次序的条件策略执行", "",
                  "按评审次序划分工况。默认按保证触发执行。R+ 列按可能触发统计。空分母为 NA。", "",
                  _table(("方法", "II 召回", "II R−", "II R+", "有规则 R−", "有规则 R+", "条件精度",
                          "条件 AIAR", "策略 AIAR", "策略 SVR", "策略净节省", "误降级", "可观测缺口", "规则缺口"),
                         ((k, _pct(c["ii_rule_recall"]), _pct(c["held_order_trigger_coverage"]),
                           _pct(c["possible"]["held_order_trigger_coverage"]), _pct(c["emitted_trigger_coverage"]),
                           _pct(c["possible"]["emitted_trigger_coverage"]), _pct(c["conditional_eligibility_precision"]),
                           _pct(c["conditional_aiar"]), _pct(c["policy_aiar"]), _pct(c["policy_svr"]),
                           _num(c["policy_net_saving"]), _pct(c["false_conditional_downgrade"]),
                           _pct(c["observable_coverage_gap"]), _pct(c["realized_rule_gap"]))
                          for k, entry in results.items() for c in [entry["conditional_policy"]])), ""])
    if data.get("protocol") == "m5":
        lines.extend(["### 5.1 评审次序与全库合并工况下的条件策略", "",
                      _table(("方法", "评审 II 折数", "合并 II 折数", "评审 II 召回", "合并 II 召回"),
                             ((key, held["ii_folds"], pooled["ii_folds"], _pct(held["ii_rule_recall"]),
                               _pct(pooled["ii_rule_recall"])) for key, entry in results.items()
                              for held, pooled in [(entry["conditional_policy"], entry["conditional_policy_pooled_regime"])])), ""])
    if data.get("include_v22"):
        lines.extend(["## 6. 拒绝归因", "", "前四列按筛选格计（B3、B4 按措施计），可观测性按动作计，确认按方案计。未记录项为 NA。", "",
                      _table(("方法", *REASONS), ((k, *(entry["rejection_counts"][r]
                          if entry["rejection_instrumented"] else "NA" for r in REASONS))
                          for k, entry in results.items())), ""])
    return "\n".join(lines)


class ExecutedPolicyEvaluator:
    """Score frozen thresholds on held-out orders, never using covered_world_ids as a sensor.

    Primary execution uses guaranteed triggers. Possible and nominal execution
    are separate scenarios, not statistical bounds on rates or net saving.
    """
    def __init__(self, adapter=None, obs_model=None):
        self.adapter = adapter
        self.obs_model = obs_model
        self._optima = {}
        self._regimes = {}

    def _optimum(self, task, model, outcomes, order):
        key = task.history_id, id(outcomes), order
        if key not in self._optima:
            eligible = select_minimax_regret(task, outcomes).eligible_worlds
            best = 0
            for ids in eligible.values():
                rect = solve_observable_rectangle(task.pool, ids, model.verifiable_features,
                                                  task.tau_cond, model)
                if rect:
                    best = max(best, len(model.guaranteed_triggers(task.pool, rect)))
            self._optima[key] = max(map(len, eligible.values()), default=0), best
        return self._optima[key]

    def evaluate(self, history, eval_order_indices, fold_label, result=None, replay_audit=None):
        orders = _indices(eval_order_indices)
        key = id(history), orders
        if key not in self._regimes:
            self._regimes[key] = _eval_regime(history, orders)
        regime = self._regimes[key]
        row = _evaluate_fold_decision(history, orders, fold_label, result, replay_audit, eval_regime=regime)
        task = history.task
        rule = result.conditional_thresholds if result else None
        sensors = feature_hints(self.adapter, task)
        obs = self.obs_model or ObservationModel(tuple(sensors))
        g = p = nominal = frozenset()
        if self.adapter is not None and not set(obs.verifiable_features) <= set(sensors):
            raise ValueError("Observation model exceeds declared sensors")
        if (rule and result.action == "u0" and rule.get("action") in task.actions[1:]
                and rule.get("thresholds") and set(rule["thresholds"]) <= set(obs.verifiable_features)):
            policy = ObservablePolicy(rule["action"], rule["thresholds"])
            g, p = policy.trigger_sets(task.pool, obs)
            nominal = {w.world_id for w in task.pool if policy.decide(w) != "u0"}
        n = len(task.pool)
        actual = {(int(s["eval_order"][1:]), s["world_id"]): s for s in row["world_scores"]}
        triggered = {(e, w): score_task_v2(history.facts[e][w], rule["action"], regime,
                                           None, False, False, task.epsilon_loss, task.hurdles,
                                           result.queries_used, result.first_counterexample, result.wall_s,
                                           track=history.track) for e in orders for w in p | nominal}

        def execute(ids):
            selected = [k for k in actual if k[1] in ids]
            scores = [triggered[k] if k[1] in ids else score for k, score in actual.items()]
            return dict(triggered=[w for e, w in selected], coverage=len(ids)/n,
                        hits=sum(triggered[k]["hit"] for k in selected),
                        adverse_triggers=sum(triggered[k]["adverse"] for k in selected),
                        policy_aiar=mean(s["adverse"] for s in scores),
                        policy_svr=mean(s["spatial_failure"] for s in scores),
                        policy_net_saving=mean(s["gain"] for s in scores))

        data = row["executed_policy"] = dict(emitted=rule is not None, usable=len(g) >= task.tau_cond*n,
                                             guaranteed=execute(g), possible=execute(p), nominal=execute(nominal))
        if "II" in (regime, row["regime"]):
            raw, optimum = map(sum, zip(*(self._optimum(task, obs, history.outcomes[e], e) for e in orders)))
            n *= len(orders)
            data.update(eligible_coverage=raw/n, optimal_coverage=optimum/n,
                        observable_coverage_gap=(raw-optimum)/n,
                        realized_rule_gap=max(0, optimum-data["guaranteed"]["hits"])/n)
        return row

    @staticmethod
    def summarize(rows, regime_key="eval_order_regime"):
        _require(rows and len({r["track"] for r in rows}) == 1, "Cannot combine tracks")
        data = [r["executed_policy"] for r in rows]
        ii = [r["executed_policy"] for r in rows if r[regime_key] == "II"]
        universal = [r["executed_policy"] for r in rows if r[regime_key] in ("I", "III")]
        emitted = [d for d in data if d["emitted"]]

        def average(group, key):
            return mean(d[key] for d in group) if group else None

        def scenario(name):
            cases = [d[name] for d in data]
            count = sum(len(c["triggered"]) for c in cases)
            return dict(triggered_interventions=count,
                        held_order_trigger_coverage=average([d[name] for d in ii], "coverage"),
                        emitted_trigger_coverage=average([d[name] for d in emitted], "coverage"),
                        conditional_eligibility_precision=_ratio(sum(c["hits"] for c in cases), count),
                        conditional_aiar=_ratio(sum(c["adverse_triggers"] for c in cases), count),
                        **{k: average(cases, k) for k in ("policy_aiar", "policy_svr", "policy_net_saving")})

        return dict(**scenario("guaranteed"), possible=scenario("possible"), nominal=scenario("nominal"),
                    histories=len({r["id"] for r in rows}), folds=len(rows), ii_folds=len(ii),
                    universal_folds=len(universal), emitted_folds=len(emitted),
                    ii_rule_recall=average(ii, "usable"), false_conditional_downgrade=average(universal, "emitted"),
                    observable_coverage_gap=average(ii, "observable_coverage_gap"),
                    realized_rule_gap=average(ii, "realized_rule_gap"))
