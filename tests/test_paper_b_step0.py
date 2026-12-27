"""Synthetic Step 0 acceptance, with no native dependencies or held-out files."""

from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import paper_b_step0 as audit
from crowd_control_agent.methods.assessment.paper_b_v2 import step0_sandbox as sand
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import (
    PricedQueryLedger,
)
from test_paper_b_v22 import task
from test_v4_replay import RULE, SOFT, row

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = dict(
    rule=RULE, soft=SOFT, calibrated=1.0, focus_after=(6, 3), focus_share=(0.5, 1 / 3)
)
T = task(32, n=12, seeds=(11, 22, 33))


@pytest.mark.parametrize("mode", ["v4_audit", "v5_sandbox"])
def test_plan(mode, capsys, tmp_path):
    cfg = tmp_path / "override.json"
    cfg.write_text(json.dumps({"bank_root": str(tmp_path / "missing")}))
    main(["plan", "--preset", "paper_b_step0_" + mode, "--config", str(cfg)])
    plan = json.loads(capsys.readouterr().out)
    assert plan["verified"] == 8 and plan["reference"] == "PhysRes-Active"
    assert plan["new_simulations"] == 0 and sum(plan["scenes"].values()) == 70
    assert not (tmp_path / "missing").exists()


def test_exact():
    assert audit.mcnemar([(True, False)] * 6 + [(None, False)]) == dict(
        paired=6, method_only=6, reference_only=0, p_value=0.03125
    )
    assert audit.mcnemar([(False, True)] * 7 + [(True, False)])["p_value"] == 18 / 256
    assert audit.mcnemar([(True, True)])["p_value"] == 1
    assert audit.mcnemar([])["p_value"] is None


def native_context(scene):
    from crowd_control_agent.experiments.track_a import fuzimiao_phase3, itaewon, lkf

    cfg = audit.gate._preset(ROOT, scene + "_ta_gate5")
    module = {"fzm": fuzimiao_phase3, "itw": itaewon, "lkf": lkf}[scene]
    adapter = SimpleNamespace(capacity=audit.read(ROOT / cfg["capacity_config"]))
    if scene == "lkf":
        adapter.layout = {
            "queues": audit.read(ROOT / cfg["layout_config"])["queue_areas"]
        }
    return audit.core.Stage(
        ROOT,
        ROOT,
        cfg,
        audit.read(ROOT / cfg["scene_config"]),
        {},
        {},
        {},
        {},
        1,
        1,
        adapter,
        module.driver(),
    )


def panel():
    rows = []
    frozen = audit.read(ROOT / audit.report.FREEZE_RELPATH)
    for scene, n in audit.SCENES.items():
        spec = audit.panel_spec(frozen, scene, native_context(scene))
        arms = {
            a: [1 if a != "u0" else 10000, a != "u0", [], []] for a in spec["actions"]
        }
        orders = [dict(seed=i, actions=arms) for i in range(5)]
        p = audit.gate._panel(orders, spec, "Tax-S", RULE)
        for h in range(n):

            def score(a):
                return audit.gate._score(
                    f"{scene}/{h}",
                    dict(
                        decision=dict(action=a, conditional_thresholds=None),
                        queries_used=5,
                    ),
                    {},
                    "仅直接下发",
                    p,
                )

            rows.append(
                (
                    scene,
                    str(h),
                    score(spec["actions"][1] if scene == "itw" else "u0"),
                    score("u0"),
                    dict(cache_misses=0, search_by_action={"a": 2}),
                    {"a": 1},
                )
            )
    return rows


def test_pooled_contract_and_export(tmp_path):
    key = ("n15", 32, "Tax-S", "仅直接下发", "A4a")
    summary, tests, details = audit.aggregate(
        key, panel(), audit.report.load_contract(), {}
    )
    assert [s["scored"] for s in summary] == [24, 22, 24, 70]
    pooled = summary[-1]
    assert pooled["method"] == audit.report.method_display_name("A4a", lang="en")
    assert pooled["intervention_recall_pct"] == pytest.approx(2200 / 70)
    assert pooled["intervention_precision_pct"] == 100
    assert pooled["mean_sim_queries"] == 5 and not details
    assert not any("legacy" in k for k in pooled)
    assert tests[-5]["method_only"] == 22
    assert tests[-5]["p_value"] == 2 / 2**22
    out = tmp_path / "report"
    audit.export(out, {"reference": "PhysRes-Active"}, summary, tests, details)
    assert json.loads((out / "summary.json").read_text()) == summary
    assert (out / "mcnemar.csv").is_file() and pooled["method"] in (
        out / "report.md"
    ).read_text()
    with pytest.raises(FileExistsError):
        audit.export(out, {}, summary, tests, details)


def test_closed_intersection_only():
    rows = panel()
    for i, item in enumerate(rows):
        if item[0] == "itw":
            rows[i] = (*item[:2], (None, None), item[3], dict(cache_misses=1), {})
    summary, tests, diffs = audit.aggregate(
        ("n00", 32, "Tax-H", "仅直接下发", "M1"),
        rows,
        audit.report.load_contract(),
        {"M1": True},
    )
    assert summary[-1]["cache_misses"] == summary[-1]["missing_histories"] == 22
    assert summary[-1]["scored"] == tests[-5]["paired"] == 48
    assert summary[-1]["search_by_action"] == {"a": 96}
    assert summary[1]["mean_sim_queries"] is None
    assert diffs[24]["result"] is None and diffs[24]["changed"] is None


def candidate(a="a", support=12):
    return sand.v4.Candidate(
        a,
        tuple(range(support)),
        {} if support == 12 else {"x": (0, support - 1)},
        "C1",
        (0, 1),
        (),
    )


def check(policy, changes, rerank=None, design=None, budget=8):
    calls = []

    def query(h, w, a, s):
        assert s in (22, 33)
        calls.append((w, a, s))
        return changes.get((w, a, s), row(-0.1, 10 if a == "u0" else 5))

    ledger = PricedQueryLedger(replace(T, budget=budget), query)
    log = []
    d = sand.confirm(
        T, policy, ledger, SOFT, RULE, [design or candidate()], rerank, log
    )
    assert len(calls) == len(set(calls)) <= budget
    return d, calls, log


def test_witness_and_fallback():
    def rerank(excluded):
        assert excluded == {(1, "a")}
        return [candidate("b"), candidate("c")]

    d, calls, log = check(sand.Variant(feedback=True), {(1, "a", 22): row(0.5)}, rerank)
    assert d.action == "b" and len(calls) == 6
    assert log[0]["failed"] == {1: "safety"}
    assert (
        check(sand.Variant(feedback=True), {(1, "a", 22): row(0.5)}, rerank, budget=5)[
            0
        ]
        is None
    )


def test_hurdle_retry_and_veto():
    policy = sand.Variant(hurdle_retry=True)
    change = {(1, "a", 22): row(-0.1, 9)}
    d, calls, log = check(policy, change)
    assert d.action == "a" and len(calls) == 8 and log[0]["failed"] == {1: "hurdle"}
    assert check(sand.Variant(), change)[0] is None
    assert check(policy, {**change, (1, "a", 33): row(0.1)})[0] is None
    for unsafe in [row(-0.1, 13), row(-0.1, 5, hard=0.1), row(0.01)]:
        d, calls, log = check(policy, {(1, "a", 22): unsafe})
        assert d is None and len(calls) == 4 and log[0]["failed"] == {1: "safety"}


@pytest.mark.parametrize("floor", [7, 5, 4, 3])
def test_sparse_confirmation(floor):
    d, calls, _ = check(
        sand.Variant(min_box_support=floor), {}, design=candidate(support=floor)
    )
    assert d and len(calls) == (4 if floor == 7 else 8)
    with pytest.raises(ValueError):
        sand.Variant(min_box_support=6)


def sample(a):
    return row(0.45 if a == "u0" else -0.1, 10 if a == "u0" else (4 if a == "a" else 6))


def simulate(policy, miss=None):
    keys = []
    adapter = SimpleNamespace(
        verifiable_feature_hints={"x": ("gate", "people")},
        predict_macro=lambda t, w, a: sample(a),
    )

    def load(k):
        keys.append(k)
        if len(keys) == miss:
            return None
        a = k[3]
        y = sample(a)
        return dict(
            action=a,
            score=dict(J=y.J, effective=True),
            signed_margin=y.margin,
            facility_margins=y.facility_margins,
            facility_summaries=y.facility_summaries,
        )

    result, diag = sand.replay(T, adapter, "n15", load, SETTINGS, policy)
    return result, diag, keys


def test_combined_cache_only_focus_and_streams():
    policy = sand.Variant(True, True, 4, 2, True)
    result, diag, keys = simulate(policy)
    assert diag["pruned"] == list("bcde")
    assert set(diag["search_by_action"]) == {"u0", "a"}
    assert result["queries_used"] == len(set(keys)) == len(keys) <= 32
    seeds = [k[-1] for k in keys]
    assert 22 in seeds and set(seeds[: seeds.index(22)]) == {11}
    assert set(seeds[seeds.index(22) :]) <= {22, 33}
    for index in (1, len(keys)):
        result, diag, used = simulate(policy, index)
        assert result is None and used == keys[:index]
        assert diag["cache_misses"] == 1 and diag["missing_keys"] == [keys[index - 1]]


@pytest.mark.parametrize("scene", list(audit.SCENES))
def test_real_schedule_and_seal_layout(scene, tmp_path):
    core = audit.core
    cfg = audit.gate._preset(ROOT, scene + "_ta_gate5")
    ctx = core.Stage(
        ROOT, tmp_path / "search", cfg, {}, {}, {"h": {}}, {}, {}, 1, 1, None, None
    )
    frozen = audit.read(ROOT / audit.report.FREEZE_RELPATH)
    sha = audit.sha(ROOT / audit.report.FREEZE_RELPATH)
    backend = SimpleNamespace(
        ctx=ctx,
        binding="reg",
        pools_hash="pool",
        tasks={(t, "h"): T for t in audit.TRACKS},
    )

    def decision(mid, b):
        return dict(
            history_id="h",
            queries_used=0,
            budget=b,
            paid_keys=[],
            cell_hashes=[],
            decision=core.plain(sand.v4.decision(mid)),
            **audit.AUDIT,
        )

    def write(path, **fields):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(core.sealed(fields, "seal_sha256")))

    for t in audit.TRACKS:
        for label, mid, _, _, budgets in ctx.suite(plan=True):
            write(
                core.seal_path(ctx.out, t, label),
                registration="reg",
                pools_sha256="pool",
                noise_tag=t,
                freeze_sha256=core.EXPECTED,
                label=label,
                method_id=mid,
                decisions=[decision(mid, b) for b in budgets],
            )
    for b, t, m, extra in audit.schedule(ROOT, scene, frozen):
        folder = (
            "v4_campaign/seals_v4_campaign"
            if extra
            else "lkf_ta_val_v4_search/seals_v4"
        )
        path = tmp_path / folder / scene / f"B{b}" / t / (m["label"] + ".seal.json")
        write(
            path,
            scene=scene,
            budget=b,
            tag=t,
            method=m,
            registration_sha256="reg",
            freeze_sha256=sha,
            decisions=[decision(m["method_id"], b)],
            **extra,
            **audit.AUDIT,
        )
    snapshot = {p: audit.sha(p) for p in tmp_path.rglob("*.json")}
    groups = audit.load_groups(ROOT, tmp_path, scene, backend, frozen, sha, False)
    assert len(groups) == 42 * 7 + 88
    assert (
        len(audit.load_groups(ROOT, tmp_path, scene, backend, frozen, sha, True)) == 2
    )
    assert {p: audit.sha(p) for p in tmp_path.rglob("*.json")} == snapshot
    skipped = []
    for label in ("B5", "B5+Cert"):
        missing = core.seal_path(ctx.out, "n15", label)
        missing.unlink()
    partial = audit.load_groups(
        ROOT, tmp_path, scene, backend, frozen, sha, False, skipped
    )
    assert set(groups) - set(partial) == {
        ("n15", b, label) for b in core.BUDGETS for label in ("B5", "B5+Cert")
    }
    assert {r["path"] for r in skipped} == {
        str(core.seal_path(ctx.out, "n15", label)) for label in ("B5", "B5+Cert")
    }
    missing.write_text("{}")
    with pytest.raises(KeyError, match="seal_sha256"):
        audit.load_groups(ROOT, tmp_path, scene, backend, frozen, sha, False, [])
    missing.unlink()
    required = core.seal_path(ctx.out, "n15", "B4")
    saved = required.read_bytes()
    required.unlink()
    with pytest.raises(FileNotFoundError):
        audit.load_groups(ROOT, tmp_path, scene, backend, frozen, sha, False, [])
    required.write_bytes(saved)
    path.write_text(path.read_text().replace('"reg"', '"changed"'))
    with pytest.raises(ValueError, match="seal_sha256"):
        audit.load_groups(ROOT, tmp_path, scene, backend, frozen, sha, False, [])
    path.unlink()
    with pytest.raises(FileNotFoundError):
        audit.load_groups(ROOT, tmp_path, scene, backend, frozen, sha, False, [])


def test_exact_narrowing_masks_second_failed_world():
    import numpy as np

    ids = list(range(12))
    cells = [(w, a) for w in ids for a in T.actions]
    index = {k: i for i, k in enumerate(cells)}
    model = SimpleNamespace(
        task=replace(T, tau_cond=3 / 12),
        macro=dict.fromkeys(ids),
        cells=cells,
        index=index,
        base=[index[w, "u0"] for w, a in cells],
        interval=lambda *args: (0, 0),
    )
    vec = np.zeros(len(cells))
    view = SimpleNamespace(h=vec, s=vec, hw=vec, sw=vec, saving=vec, j=vec)
    labels = np.array(["C1"] * len(cells))
    info = view, labels, {index[w, "a"]: "C1" for w in ids}, set(), set()
    result = sand.ranked(
        model, RULE, info, sand.v4.ObservationModel(("x",)), {}, {(10, "a")}
    )
    assert result[0].worlds == tuple(range(10))
    assert labels[index[10, "a"]] == "C1"


def test_default_replay_matches_frozen_queries():
    from test_v4_campaign import PARAMS

    frozen = sand.v4.PhysResActiveV4(*PARAMS)
    t = replace(T, search_seeds=(11, 22), tau_cond=7 / 12)

    def query(h, w, a, s):
        return sample(a)

    adapter = SimpleNamespace(
        verifiable_feature_hints={"x": ("gate", "people")},
        predict_macro=lambda t, w, a: sample(a),
    )
    ledger = PricedQueryLedger(t, query)
    baseline = frozen(t, adapter, ledger)
    result, diag, keys = simulate(sand.Variant())
    assert [k[2:] for k in keys] == [r.key for r in ledger.call_log]
    assert baseline.action == result["decision"]["action"]


@pytest.mark.parametrize("sandbox", [False, True])
def test_three_scene_cli_pipeline(monkeypatch, tmp_path, capsys, sandbox):
    """Exercise real CLI, Gate 5 scoring and exports with synthetic I/O boundaries."""
    from crowd_control_agent.experiments.stage25_selection import CONDITIONAL
    from crowd_control_agent.methods.assessment.paper_b_v2 import (
        step0_sandbox as module,
    )

    seen = []

    def bank(root, banks, cfg, workers):
        scene = cfg["scene"]
        histories = {
            str(i): dict(final_evaluation_seeds=[101, 102, 103, 104, 105])
            for i in range(audit.SCENES[scene])
        }
        tasks = {
            (tag, h): replace(T, history_id=h)
            for tag in audit.TRACKS
            for h in histories
        }
        adapter = SimpleNamespace(
            predict_macro=lambda t, w, a: sample(a),
            verifiable_feature_hints={"x": ("gate", "people")},
        )
        ctx = audit.core.Stage(
            root,
            banks,
            {},
            dict(scene=scene),
            {},
            histories,
            {},
            {},
            1,
            1,
            adapter,
            None,
        )

        native = native_context(scene)
        adapter.capacity = native.adapter.capacity
        ctx = replace(ctx, driver=native.driver)

        def load(key):
            seen.append((scene, key[-1]))
            return None

        return ctx, SimpleNamespace(load=load, tasks=tasks), tasks

    def groups(root, ref, scene, backend, *args):
        rows = {
            h: dict(
                queries_used=0,
                paid_keys=[],
                decision=dict(action="u0", conditional_thresholds=None),
            )
            for tag, h in backend.tasks
        }
        result = {
            (t, b, "A5o"): rows
            for t in audit.TRACKS
            for b in ([32] if sandbox else audit.core.BUDGETS)
        }

        if not sandbox:
            if scene == "lkf":
                result["n15", 32, "B5"] = rows
            else:
                args[-1].append(
                    dict(
                        scene=scene,
                        track="n15",
                        method="B5",
                        path=f"/{scene}/n15/B5.seal.json",
                    )
                )
        return result

    def truth(ctx, tasks, spec, checks):
        scene = ctx.scene["scene"]
        if sandbox:
            assert seen.count((scene, 11)) == 2 * audit.SCENES[scene]
        arms = {a: [100, True, [], []] for a in spec["actions"]}
        panel = [dict(seed=i, actions=arms) for i in range(5)]
        return (
            {h: ({"x": 1}, panel) for h in ctx.histories},
            {
                h: dict(
                    queries_used=0,
                    decision=dict(action="u0", conditional_thresholds=None),
                )
                for h in ctx.histories
            },
        )

    monkeypatch.setattr(audit.blind, "_bank", bank)
    monkeypatch.setattr(audit, "load_groups", groups)
    monkeypatch.setattr(audit.gate, "_truth", truth)
    monkeypatch.setattr(
        module.rkhs,
        "LayeredModel",
        lambda task, macro, **kwargs: SimpleNamespace(
            task=task, hypothetical_update=lambda _: pytest.fail("imputation")
        ),
    )
    monkeypatch.setattr(module.v4, "_tails", lambda model: [0])
    cfg = tmp_path / "input.json"
    opts = dict(bank_root=str(tmp_path / "banks"), seal_root=str(tmp_path / "seals"))
    if sandbox:
        opts["variants"] = {"M1": {"feedback": True}}
    cfg.write_text(json.dumps(opts))
    folder = tmp_path / "results"
    main(
        [
            "evaluate",
            "--preset",
            "paper_b_step0_" + ("v5_sandbox" if sandbox else "v4_audit"),
            "--config",
            str(cfg),
            "--out",
            str(folder),
        ]
    )
    result = json.loads(capsys.readouterr().out)
    rows = json.loads((folder / "summary.json").read_text())
    assert result["summary_rows"] == len(rows) == (64 if sandbox else 456)
    assert {r["delivery"] for r in rows} == {"仅直接下发", CONDITIONAL}
    assert {r["taxonomy"] for r in rows} == {"Tax-H", "Tax-S"}
    if sandbox:
        missed = [r for r in rows if r["variant"] == "M1" and r["scene"] == "pooled"]
        assert len(missed) == 8 and all(
            r["cache_misses"] == 70 and not r["scored"] for r in missed
        )
        assert len(json.loads((folder / "histories.json").read_text())) == 1120
    else:
        skipped = audit.read(folder / "run.json")["skipped_baseline_seals"]
        assert len(skipped) == 2 and all(
            r["path"] in (folder / "report.md").read_text() for r in skipped
        )
        assert Counter(r["scored"] for r in rows if r["scene"] == "pooled") == {
            70: 112,
            24: 4,
        }
        assert sum(not r["ranked"] for r in rows) == 224
    assert not (tmp_path / "banks").exists() and not (tmp_path / "seals").exists()


@pytest.mark.parametrize("scene", audit.SCENES)
def test_native_truth_menu_and_bindings(scene, tmp_path, monkeypatch):
    frozen = audit.read(ROOT / audit.report.FREEZE_RELPATH)
    ctx = native_context(scene)
    menu = set(ctx.driver.expected_facilities(ctx))
    original = frozen["scenes"][scene]
    registered = {
        (f, r["metric"]) for r in original["facility_registry"] for f in r["facilities"]
    }
    assert (registered == menu) == (scene == "lkf")
    spec = audit.panel_spec(frozen, scene, ctx)
    assert spec["expected_monitor_count"] == len(menu)
    assert original == audit.read(ROOT / audit.report.FREEZE_RELPATH)["scenes"][scene]
    state = {"x": 1}
    digest = audit.gate.digest(state)
    ctx = replace(
        ctx,
        preset={"truth_archive": str(tmp_path)},
        histories={"h": {"final_evaluation_seeds": [101]}},
        driver=replace(ctx.driver, hidden_truth_state=lambda *_: state),
    )
    monkeypatch.setattr(audit.core.methods, "omniscient_oracle", lambda *a, **kw: {})
    name = "truth_scores/h/o0.json"
    path = tmp_path / name
    path.parent.mkdir(parents=True)
    index = tmp_path / "truth_evaluation.json"
    rows = [
        dict(facility=f, metric=m, grid_complete=True, exceedance=False)
        for f, m in menu
    ]
    actions = spec["actions"]
    raw = dict(
        history_id="h",
        seed=101,
        truth_state_sha256=digest,
        simulation_threads=1,
        platform="linux",
        scores={a: dict(J=1, effective=False, margin=0) for a in actions},
        facility_summaries=dict.fromkeys(actions, rows),
        signed_margin=dict.fromkeys(actions, 0),
        facility_margins={a: {} for a in actions},
    )

    def write(order):
        path.write_text(json.dumps(order))
        index.write_text(
            json.dumps(
                dict(
                    files={name: audit.sha(path)},
                    results={"h": dict(truth_state_sha256=digest)},
                )
            )
        )
        return {"truth": audit.sha(index)}

    def load(check, config=spec):
        return audit.gate._truth(ctx, {("n15", "h"): T}, config, check)

    order = audit.core.sealed(raw, "order_sha256")
    check = write(order)
    data, _ = load(check)
    assert all(not arm[3] for arm in data["h"][1][0]["actions"].values())
    if scene == "lkf":
        with pytest.raises(ValueError, match="facility registry"):
            load(check, dict(spec, facility_registry=[]))
    else:
        for field in ("soft", "hard_metrics"):
            bad = {"scenes": {scene: dict(original, **{field: []})}}
            with pytest.raises(ValueError, match=field):
                audit.panel_spec(bad, scene, ctx)
    with pytest.raises(ValueError, match="truth index"):
        load({"truth": "bad"})
    path.write_text(path.read_text() + " ")
    with pytest.raises(ValueError, match="Order mismatch"):
        load(check)
    with pytest.raises(ValueError, match="order_sha256"):
        load(write(dict(order, order_sha256="bad")))
    for change in (dict(seed=102), dict(truth_state_sha256="bad")):
        with pytest.raises(ValueError, match="Order mismatch"):
            load(write(audit.core.sealed(dict(raw, **change), "order_sha256")))
