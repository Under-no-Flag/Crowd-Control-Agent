"""Offline gates with synthetic cache cells and the real V4 kernel."""

from dataclasses import asdict, replace
from types import SimpleNamespace
import json
import os

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import paper_b_step0 as audit
from crowd_control_agent.methods.assessment.paper_b_v2 import v5_gate as g
from test_paper_b_step0 import (
    ROOT,
    T,
    SETTINGS,
    RULE,
    SOFT,
    candidate,
    sample,
    panel,
    row,
)


def run(b, name="V5a", miss=None, unsafe=None):
    keys = []
    adapter = SimpleNamespace(
        verifiable_feature_hints={"x": ("gate", "people")},
        predict_macro=lambda t, w, a: sample(a),
    )

    def load(key):
        keys.append(key)
        if len(keys) == miss:
            return None
        a = key[3]
        y = row(0.7) if key[4] != 11 and a == unsafe else sample(a)
        return dict(
            action=a,
            score=dict(J=y.J, effective=True),
            signed_margin=y.margin,
            facility_margins=y.facility_margins,
            facility_summaries=y.facility_summaries,
        )

    result, diag = g.replay(
        replace(T, budget=b), adapter, "n15", load, SETTINGS, g.VARIANTS[name]
    )
    assert len(keys) == len(set(keys)) == diag["queries_used"] <= b
    assert {k[-1] for k in keys} <= {11, 22, 33}
    return result, diag, keys


def test_plan(capsys):
    main(["plan", "--preset", "paper_b_step0_v5_gate"])
    plan = json.loads(capsys.readouterr().out)
    assert (
        plan["verified"]
        == audit.report.validate_freeze_alignment(ROOT)["freeze_sources_verified"]
        == 8
    )
    assert plan["new_simulations"] == 0
    assert list(plan["variants"]) == ["V5a", "V5b", "V5c", "V5d", "V5e"]
    assert sum(plan["scenes"].values()) == 70
    assert sorted(plan["budgets"]) == [12, 16, 24, 32, 48, 64, 96]


@pytest.mark.parametrize("name", ["V5a", "V5"])
@pytest.mark.parametrize("b", audit.core.BUDGETS)
def test_budget(b, name):
    result, d, keys = run(b, name)
    assert result and d["cache_closed"]
    assert d["confirmation_queries"] == sum(k[-1] != 11 for k in keys)
    assert sum(d["search_by_action"].values()) == sum(k[-1] == 11 for k in keys)
    assert d["attempts"][0]["search_queries"] == min(24, b - 4)


def test_miss():
    result, d, keys = run(32, miss=26)
    assert result is None and not d["cache_closed"] and d["missing_keys"] == keys[-1:]
    assert d["attempts"][-1]["status"] == "missing"


def test_incumbent(monkeypatch):
    first = replace(candidate("a", 8), priority=(True,))
    upgrade = replace(candidate("b"), priority=(False,))

    def plans(model, *args):
        yield first
        if len(model.observations) > 30:
            yield upgrade

    monkeypatch.setattr(g, "plans", plans)
    result, d, _ = run(48, unsafe="b")
    assert [a["status"] for a in d["attempts"]] == ["pass", "reject"]
    assert result["decision"]["conditional_thresholds"]["action"] == "a"


def make_model():
    return g.LayeredModel(
        T,
        {w.world_id: {a: sample(a) for a in T.actions} for w in T.pool},
        soft=SOFT,
        radius=1.0,
        solver_mode="socp",
        enable_signed_low_rank=True,
    )


@pytest.mark.parametrize("arm", ["a", "u0"])
def test_conflicting_confirmation(arm):
    model = make_model().hypothetical_update(
        {(0, a, 11): sample(a) for a in ("u0", "a")}
    )
    new = {k: sample(k[1]) for k in g.v4.confirm_keys(candidate(), (22,))}
    conflict = (0, arm, 22)
    new[conflict] = row(0.7, hard=1.0)
    broken = model.hypothetical_update({conflict: new[conflict]})
    assert not broken.safety_model("H", arm)[0].feasible
    updated = g.assimilate(model, new)
    assert set(updated.observations) == set(model.observations) | (set(new) - {conflict})
    for a in ("a", "u0"):
        assert all(updated.safety_model(c, a)[0].feasible for c in ("H", "S"))
        assert all(updated.model(c, a).feasible for c in ("J", "delta"))
    if arm == "a":
        bad = g.verify(T, candidate(), (22,), new, SETTINGS)
        assert bad[0] == "safety"
        info = g.posterior(updated, RULE, {(w, "a") for w in bad})
        assert updated.index[0, "a"] in info[4]
        assert not list(g.plans(updated, info, RULE, None, {}, g.Gate()))


def test_invalid_paid_cell_is_masked():
    model = make_model().hypothetical_update({
        (0, "u0", 11): sample("u0"),
        (0, "a", 11): sample("a"),
        (0, "a", 22): row(0.7, hard=1.0),
    })
    i = model.index[0, "a"]
    info = g.posterior(model, RULE, set())
    view, labels, paid, visited, rejected = info
    assert view.invalid[i] and i in visited
    assert labels[i] == "-" and i not in paid and i in rejected
    assert not list(g.plans(model, info, RULE, None, {}, g.Gate()))


def test_neighbor():
    model = make_model()
    i = model.index[1, "a"]
    before = g.posterior(model, RULE, set())[0].s[i]
    model = model.hypothetical_update(
        {(0, "u0", 22): sample("u0"), (0, "a", 22): row(0.15)}
    )
    view, labels, paid, visited, rejected = g.posterior(model, RULE, {(0, "a")})
    assert view.s[i] != pytest.approx(before)
    assert not paid and not visited and model.index[0, "a"] in rejected


@pytest.mark.parametrize(
    "variant,support,expected", [("V5b", 5, 2), ("V5b", 7, 1), ("V5c", 7, 2)]
)
def test_guard(variant, support, expected):
    d = candidate("a", support)
    policy = g.VARIANTS[variant]
    assert g.orders(d, policy, {"a"}) == expected
    assert g.orders(candidate("b", 7), policy, {"a"}) == 1
    checks = {k: sample(k[1]) for k in g.v4.confirm_keys(d, (22, 33))}
    checks[0, "a", 33] = row(0.1, hard=0.1)
    assert g.verify(T, d, (22, 33), checks, SETTINGS)[0] == "safety"


def test_subset(tmp_path):
    items = panel()
    sc, h, current, ref, diag, counts = items[24]
    items[24] = (
        sc,
        h,
        (None, None),
        current,
        dict(cache_misses=1, missing_keys=[("n15", h, 0, "a", 22)]),
        counts,
    )
    summary, tests, details = audit.aggregate(
        ("n15", 32, "Tax-S", "仅直接下发", "V5b"),
        items,
        audit.report.load_contract(),
        g.VARIANTS,
    )
    r = summary[-1]
    assert (
        r["closed_histories"] == r["closed_opportunities"] == tests[-5]["paired"] == 69
    )
    assert r["v4_same_subset_recall_pct"] == 0 and r["net_recall_hits_vs_v4"] == 21
    out = tmp_path / "gate"
    audit.export(
        out,
        dict(reference="PhysRes-Active", preset="paper_b_step0_v5_gate"),
        summary,
        tests,
        details + [dict(details[24], budget=96)],
    )
    missing = json.loads((out / "missing_keys.json").read_text())
    assert missing["B32"]["V5b"]["count"] == missing["all"]["union"]["count"] == 1
    assert missing["all"]["V5b"]["keys"] == [["itw", "n15", h, 0, "a", 22]]


def test_late_candidate(monkeypatch):
    def late(model, *args):
        if len(model.observations) >= 28:
            yield candidate()

    monkeypatch.setattr(g, "plans", late)
    result, d, _ = run(32)
    assert d["attempts"][0]["search_queries"] == 28
    assert result["decision"]["action"] == "a"


def test_coverage():
    policy = g.VARIANTS["V5d"]
    small = replace(candidate(support=5), priority=(True, False))
    large = replace(candidate(support=13), priority=(True, True), grade="C2")
    assert g.better(large, small, policy)
    assert not g.better(replace(large, worlds=large.worlds[:-1]), small, policy)
    assert not g.better(large, replace(candidate(), priority=(False, True)), policy)


@pytest.mark.parametrize("name", ["V5e", "V5"])
def test_discount_preserves_high_gain(monkeypatch, name):
    model = SimpleNamespace(
        task=T,
        cells=[(0, "a"), (0, "b")],
        soft=SOFT,
        observations={(0, "a", 11): None, (1, "a", 11): None},
    )
    monkeypatch.setattr(
        g.v4, "pair_at", lambda *args: SimpleNamespace(classify=lambda r: ("-", ()))
    )

    def nxt(model, info, *args, **kwargs):
        return (("a",), False, gain) if 1 in info[4] else (("b",), False, 1.0)

    monkeypatch.setattr(g.v4, "next_query", nxt)
    for gain, expected in [(3, "b"), (5, "a")]:
        assert g.acquire(
            model,
            (None, None, {}, set(), set()),
            None,
            {},
            8,
            20,
            SETTINGS,
            g.VARIANTS[name],
        ) == (expected,)


def bank(root, banks, cfg, workers):
    from test_paper_b_step0 import native_context

    scene = cfg["scene"]
    histories = {
        str(i): dict(final_evaluation_seeds=[101]) for i in range(audit.SCENES[scene])
    }
    tasks = {
        (tag, h): replace(T, history_id=h) for tag in audit.TRACKS for h in histories
    }
    ctx = replace(native_context(scene), histories=histories)
    return (
        ctx,
        SimpleNamespace(
            binding="synthetic",
            tasks=tasks,
            load=lambda key: {} if key[3] == "u0" and key[1] == "0" else None,
        ),
        tasks,
    )


def miss(task, macro, tag, load, settings, variant):
    return None, dict(
        cache_misses=1,
        missing_keys=[(tag, task.history_id, 0, "a", 22)],
        search_by_action={},
    )


def _synthetic_init(*args):
    for name in (
        "OPENBLAS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        assert os.environ[name] == "1"
    audit.blind._bank = bank
    g.replay = miss
    audit._init_worker(*args)


@pytest.mark.parametrize("scene", audit.SCENES)
def test_fill_preset(scene, capsys):
    name = f"{scene}_ta_val_v5_fill"
    expected = audit.gate._preset(ROOT, f"{scene}_ta_val_v4_fill")
    expected.update(
        id=name,
        missing_cells_file=f"native_banks/{scene}_ta_val_search/v5_missing_cells.json",
    )
    assert audit.gate._preset(ROOT, name) == expected
    main(["plan", "--preset", name])
    plan = json.loads(capsys.readouterr().out)
    assert plan["stage_mode"] == "track_a_cache_fill"
    main(["plan", "--preset", f"{scene}_ta_val_v4_fill"])
    assert plan == dict(json.loads(capsys.readouterr().out), id=name)


@pytest.mark.parametrize(
    "bad",
    [
        {"variants": []},
        {"variants": ["V5z"]},
        {"budgets": []},
        {"budgets": [32.0]},
        {"budgets": [13]},
    ],
)
def test_bad_selection(tmp_path, bad, capsys):
    path = tmp_path / "overlay.json"
    path.write_text(json.dumps(bad))
    with pytest.raises(SystemExit):
        main(["plan", "--preset", "paper_b_step0_v5_gate", "--config", str(path)])
    assert "Invalid V5" in capsys.readouterr().err


@pytest.mark.parametrize("workers", ["0", "-1"])
def test_bad_workers(workers, capsys):
    with pytest.raises(SystemExit):
        main(["plan", "--preset", "paper_b_step0_v5_gate", "--workers", workers])
    assert "positive --workers" in capsys.readouterr().err


@pytest.fixture
def synthetic_gate(monkeypatch):
    def groups(root, ref, scene, backend, *args, **kwargs):
        rows = {
            h: dict(
                queries_used=0,
                paid_keys=[],
                decision=dict(action="u0", conditional_thresholds=None),
            )
            for t, h in backend.tasks
        }
        return {(t, b, "A5o"): rows for t in audit.TRACKS for b in audit.core.BUDGETS}

    def truth(ctx, tasks, spec, checks):
        arms = {a: [100, True, [], []] for a in spec["actions"]}
        orders = [dict(seed=i, actions=arms) for i in range(5)]
        return {h: ({}, orders) for h in ctx.histories}, {}

    monkeypatch.setattr(audit.blind, "_bank", bank)
    monkeypatch.setattr(audit, "load_groups", groups)
    monkeypatch.setattr(audit.gate, "_truth", truth)
    monkeypatch.setattr(g, "replay", miss)


def test_champion_preset(synthetic_gate, monkeypatch, tmp_path, capsys):
    preset = "paper_b_v5_champion_eval"
    cfg = audit.gate._preset(ROOT, preset)
    assert cfg["benchmark"] == "paper_b_step0" and cfg["mode"] == "v5_gate"
    champion = g.Gate(min_box_support=7, dead_arm=True, fwer_guard=False, lock_c1="none")
    assert g.VARIANTS["V5"] == champion
    assert g.VARIANTS["V5a"] == replace(champion, dead_arm=False)

    main(["plan", "--preset", preset])
    plan = json.loads(capsys.readouterr().out)
    assert list(plan["variants"]) == ["V5a", "V5"]
    assert plan["variants"]["V5"] == asdict(champion)
    assert plan["budgets"] == list(audit.core.BUDGETS)
    assert plan["new_simulations"] == 0

    # Exercise the bare command with the preset's output isolated from real runs.
    out = tmp_path / cfg["default_out"]
    monkeypatch.setattr(
        "crowd_control_agent.cli.read", lambda _: dict(cfg, default_out=str(out))
    )
    main(["evaluate", "--preset", preset])
    result = json.loads(capsys.readouterr().out)
    assert result["out"] == str(out.resolve())
    assert result["variants"] == plan["variants"]
    assert result["verified"] == plan["verified"] == 8
    assert audit.report.validate_freeze_alignment(ROOT)["freeze_sources_verified"] == 8
    summary = json.loads((out / "summary.json").read_text())
    assert {(r["variant"], r["budget"]) for r in summary} == {
        (v, b) for v in ("V5a", "V5") for b in audit.core.BUDGETS
    }
    missing = json.loads((out / "missing_keys.json").read_text())["all"]
    assert set(missing) == {"V5a", "V5", "union"}
    assert missing["V5"]["count"] == missing["V5a"]["count"] == 140


def test_all_panels(synthetic_gate, monkeypatch, tmp_path, capsys):
    out = tmp_path / "gate"
    main(["evaluate", "--preset", "paper_b_step0_v5_gate", "--out", str(out)])
    result = json.loads(capsys.readouterr().out)
    assert result["summary_rows"] == 1120 and result["paired_tests"] == 5600
    assert len(json.loads((out / "histories.json").read_text())) == 19600
    assert (
        json.loads((out / "missing_keys.json").read_text())["all"]["union"]["count"]
        == 140
    )

    names = ["V5a", "V5b", "V5e"]
    path = tmp_path / "overlay.json"
    path.write_text(json.dumps(dict(variants=names, budgets=[12, 96])))
    main(
        [
            "evaluate",
            "--preset",
            "paper_b_step0_v5_gate",
            "--config",
            str(path),
            "--out",
            str(tmp_path / "subset"),
        ]
    )
    assert json.loads(capsys.readouterr().out)["summary_rows"] == 192
    path.write_text(json.dumps(dict(variants=names)))
    outputs = []
    for workers in (1, 2):
        if workers == 2:
            # Spawn starts a fresh interpreter. Install the same fixtures there.
            monkeypatch.setattr(audit, "_init_worker", _synthetic_init)
        folder = tmp_path / str(workers)
        main(
            [
                "evaluate",
                "--preset",
                "paper_b_step0_v5_gate",
                "--config",
                str(path),
                "--workers",
                str(workers),
                "--out",
                str(folder),
            ]
        )
        plan = json.loads(capsys.readouterr().out)
        assert list(plan["variants"]) == names and plan["budgets"] == list(
            audit.core.BUDGETS
        )
        outputs.append({p.name: p.read_bytes() for p in folder.iterdir()})
        for scene, count in audit.SCENES.items():
            cells = json.loads(outputs[-1][f"missing_cells_{scene}.json"])
            expected = sorted(
                (t, str(i), 0, a, 22)
                for t in audit.TRACKS
                for i in range(count)
                for a in ("a", "u0")
                if i or a != "u0"
            )
            assert cells == [audit.core.cell_dict(key) for key in expected]
    assert outputs[0] == outputs[1]


@pytest.mark.parametrize("name,retry_orders", [("V5b", 1), ("V5c", 2)])
def test_rejected_action_retry(monkeypatch, name, retry_orders):
    def retry(model, info, *args):
        if model.index[0, "a"] not in info[4]:
            yield candidate()
        else:
            assert info[1][model.index[0, "a"]] == "-"
            assert (0, "a", 22) not in model.observations
            assert (0, "u0", 22) in model.observations
            assert model.index[0, "a"] not in info[2]
            yield replace(
                candidate(support=8), worlds=tuple(range(2, 10)), witnesses=(2, 3)
            )

    monkeypatch.setattr(g, "plans", retry)
    _, d, keys = run(48, name, unsafe="a")
    assert (0, "a", 22) in [k[2:] for k in keys]
    assert [x["orders"] for x in d["attempts"]] == [1, retry_orders]
    assert ((2, "a", 33) in [k[2:] for k in keys]) == (retry_orders == 2)


def test_sparse_purchase(monkeypatch):
    monkeypatch.setattr(g, "plans", lambda *args: [candidate(support=5)])
    result, d, keys = run(32, "V5b")
    assert d["confirmation_queries"] == 8 and result["queries_used"] == 32
    assert [k[-1] for k in keys] == [11] * 24 + [22] * 4 + [33] * 4


def test_finalists_overlay(tmp_path, capsys):
    names = ["V5f", "V5g", "V5h"]
    path = tmp_path / "overlay.json"
    path.write_text(json.dumps({"variants": names}))
    main(["plan", "--preset", "paper_b_step0_v5_gate", "--config", str(path)])
    assert list(json.loads(capsys.readouterr().out)["variants"]) == names
    assert [g.VARIANTS[n].dead_arm for n in names] == [True, True, False]
    assert all(g.VARIANTS[n].min_box_support == 7 for n in names)
    with pytest.raises(ValueError, match="lock_c1"):
        g.Gate(lock_c1="invalid")


@pytest.mark.parametrize("budget", audit.core.BUDGETS)
def test_history_guard(budget):
    d = candidate("b", 7)
    for name, policy in g.VARIANTS.items():
        counts = [g.orders(d, policy, {"a"}, n, budget) for n in range(4)]
        if name in ("V5f", "V5g", "V5h"):
            assert counts == [1, 2 if budget >= 48 else 1, 2, 2]
        else:
            assert counts == [1] * 4


@pytest.mark.parametrize("budget", [32, 48])
def test_guard_across_actions(monkeypatch, budget):
    designs = [candidate("a", 7), candidate("b", 8)]
    monkeypatch.setattr(g, "plans", lambda *args: designs)
    _, diag, keys = run(budget, "V5f", unsafe="a")
    assert [x["status"] for x in diag["attempts"]] == ["reject", "pass"]
    assert [x["orders"] for x in diag["attempts"]] == [1, 2 if budget >= 48 else 1]
    assert ((0, "b", 33) in [k[2:] for k in keys]) == (budget >= 48)


@pytest.mark.parametrize("name", ["V5f", "V5g", "V5h", "V5a"])
def test_box_lock(monkeypatch, name):
    first = replace(candidate("a", 7), priority=(2,))
    other = replace(candidate("b", 8), priority=(1,))
    direct = replace(candidate("b"), priority=(0,))

    def plans(model, *args):
        yield first
        if len(model.observations) >= 36:
            yield other
        if len(model.observations) >= 48:
            yield direct

    monkeypatch.setattr(g, "plans", plans)
    _, diag, keys = run(64, name)
    supports = [x["support"] for x in diag["attempts"]]
    if name == "V5g":
        assert supports == [7] and len(keys) == 28
    elif name == "V5a":
        assert supports == [7, 8, 12]
    else:
        assert supports == [7, 12]


def test_guard_never_falls_back_to_one_seed(monkeypatch):
    designs = [
        replace(candidate("a", 7), worlds=tuple(range(i, i + 7)), witnesses=(i, i + 1))
        for i in (0, 2, 4)
    ]
    monkeypatch.setattr(g, "plans", lambda *args: designs)
    _, diag, keys = run(48, "V5h", unsafe="a")
    assert [x["orders"] for x in diag["attempts"]] == [1, 2]
    assert len(keys) == 44
    assert (4, "a", 22) not in [k[2:] for k in keys]


def test_stop_keeps_searching_after_c2(monkeypatch):
    first = replace(candidate("a", 7), grade="C2", priority=(1,))
    upgrade = replace(candidate("b", 8), priority=(0,))
    monkeypatch.setattr(
        g, "plans", lambda model, *_: [first] if len(model.observations) < 36 else [upgrade]
    )
    _, diag, _ = run(64, "V5g")
    assert [x["grade"] for x in diag["attempts"]] == ["C2", "C1"]
