"""Campaign acceptance on static registrations and synthetic search outcomes only."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis.opportunity import fit_threshold
from crowd_control_agent.cli import main
from crowd_control_agent.experiments import track_a_v4_campaign as campaign
from crowd_control_agent.experiments.track_a import phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2 import physres_v4 as v4, v4_ablations as ab
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.sampling import maximin_latin_hypercube_worlds
from crowd_control_agent.provenance import read, sha, write
from test_lkf_v4_blind import ROOT, PRESETS, bank, setup, synthetic_cell
from test_paper_b_v22 import task
from test_v4_replay import RULE, SOFT, row

PARAMS = ("A5o", SOFT, RULE, 1., (6, 3), (.5, 1/3))
HINTS = {"x": ("gate", "people")}
NAMES = ["paper_b_v4_batch_" + k for k in ("b_ablations", "a1_budgets", "a2_fixed_pairs", "a2_fixed_b32")]


def execute(method, t, cutoff=100, cost=10., prior=None):
    def sample(w, a):
        return row(.45 if a == "u0" or w >= cutoff else -.1, cost)

    cells = {}

    def query(h, w, a, s):
        cells[w, a, s] = sample(w, a)
        return cells[w, a, s]

    adapter = SimpleNamespace(verifiable_feature_hints=HINTS,
                              predict_macro=prior or (lambda t, w, a: sample(w.world_id, a)))
    return method(t, adapter, PricedQueryLedger(t, query)), cells


@pytest.mark.parametrize("seeds", [(11, 22), (11, 22, 33)])
def test_injection_parity(seeds):
    params = v4.PhysResActiveV4(*PARAMS)
    t = task(32, n=6, seeds=seeds)

    def injected(*args):
        return ab._run_v4_with_model(params, *args, model_cls=v4.LayeredModel,
                                     method_id=v4.METHOD_ID, extra_diag={})

    actual, paid = execute(injected, t)
    expected, original = execute(params, t)
    assert list(paid) == list(original)
    assert json.dumps(core.plain(actual), allow_nan=False) == json.dumps(core.plain(expected), allow_nan=False)


@pytest.mark.parametrize("cost", [10., 50000.])
def test_no_prior(cost):
    t = task(32, n=6)
    method = ab.A5oNoPrior(*PARAMS)
    result, paid = execute(method, t, cost=cost, prior=lambda *a: pytest.fail("macro leak"))
    assert (result, paid) == execute(method, t, cost=cost)
    assert result.diagnostics["zero_prior"] is True
    json.dumps(core.plain(result), allow_nan=False)


def test_flat_infeasible():
    method = replace(ab.A5oFlat(*PARAMS), calibrated=.001)
    result, paid = execute(method, task(n=5), prior=lambda *a: row(-.8, hard=-.9))
    assert paid and result.action == "u0" and result.diagnostics["status"] == "no_candidate"
    assert result.diagnostics["hierarchical_relaxation"] is False
    assert result.diagnostics["reason"] == "infeasible_joint_ball"


def test_flat_ignores_infeasible_legacy_facility(monkeypatch):
    facility = "b::rolling_flow"

    def prior(t, w, a):
        # This facility stays below the gate, so changing it preserves the soft maximum.
        y = row(.45 if a == "u0" else -.1)
        return replace(y, facility_margins={**y.facility_margins, facility: -.95})

    updates = []
    update = ab.FlatLayeredModel.hypothetical_update

    def capture(self, observations):
        model = update(self, observations)
        updates.append(model)
        return model

    monkeypatch.setattr(ab.FlatLayeredModel, "hypothetical_update", capture)
    method = replace(ab.A5oFlat(*PARAMS), calibrated=.2)
    result, _ = execute(method, task(n=5), prior=prior)
    model = updates[0]
    assert facility in model.samples and not model.model(facility).feasible
    assert all(model.model(g).feasible for g in ("H", "S"))
    assert result.diagnostics.get("reason") != "infeasible_joint_ball"
    assert "attempts" in result.diagnostics


@pytest.mark.parametrize("cutoff,regime", [(6, "I"), (3, "II")])
def test_fixed_arm(cutoff, regime):
    result, paid = execute(ab.A5oFixedArm("b", *PARAMS), task(32, n=6), cutoff)
    assert {a for w, a, s in paid} == {"u0", "b"}
    assert {s for w, a, s in paid} == {11, 22}
    assert result.diagnostics["fixed_arm"] == "b" and result.diagnostics["status"] == "pass"
    assert result.regime_estimate == regime
    assert (result.action if regime == "I" else result.conditional_thresholds["action"]) == "b"


def test_fixed_arm_strict_adapter():
    t = task(32, n=6)
    paid = set()
    predicted = set()

    class StrictAdapter:
        actions = t.actions
        hurdles = t.hurdles

        def _check(self, task):
            if task.actions != self.actions or task.hurdles != self.hurdles:
                raise ValueError("Expected full menu")

        def verifiable_feature_hints(self, task):
            self._check(task)
            return HINTS

        def predict_macro(self, task, world, action):
            self._check(task)
            predicted.add(action)
            return row(.45 if action == "u0" else -.1)

    def query(h, w, a, s):
        paid.add(a)
        return row(.45 if a == "u0" else -.1)

    result = ab.A5oFixedArm("b", *PARAMS)(t, StrictAdapter(), PricedQueryLedger(t, query))
    assert result.diagnostics["status"] == "pass" and result.action == "b"
    assert predicted == paid == {"u0", "b"}


@pytest.mark.parametrize("budget", [12, 32, 96])
@pytest.mark.parametrize("cutoff", [0, 16, 32])
def test_fixed_pairs(budget, cutoff):
    t = task(budget, n=32)
    result, cells = execute(ab.FixedPairsThreshold("a", SOFT, RULE), t, cutoff)
    worlds = maximin_latin_hypercube_worlds(t, min(32, budget // 2))
    keys = [(w.world_id, a, 11) for w in worlds for a in ("u0", "a")]
    assert list(cells) == keys
    ref, _, grades = fit_threshold(t, keys, cells, "a", SOFT, RULE, HINTS)
    assert dict(result.diagnostics["fit"]) == grades
    assert result.action == ref["action"]
    rect = result.conditional_thresholds
    if ref["conditional_thresholds"] is None:
        assert rect is None
    else:
        assert list(rect["covered_world_ids"]) == ref["conditional_thresholds"]["covered_world_ids"]
        assert rect["possible_world_ids"] == rect["covered_world_ids"]
        assert rect["thresholds"]["x"] == dict(ref["conditional_thresholds"]["thresholds"]["x"],
                                               sensor="gate", unit="people")


@pytest.mark.parametrize("name", NAMES + ["fzm_ta_val_v4_fill", "itw_ta_val_v4_fill"])
def test_plan(name, capsys):
    main(["plan", "--workspace", str(ROOT), "--preset", name])
    plan = json.loads(capsys.readouterr().out)
    if name in NAMES:
        assert plan["native_runs"] == 0 and plan["cache_only"]
    else:
        scene = name[:3]
        old = read(PRESETS / f"{scene}_ta_val_fill.json")
        assert read(PRESETS / (name + ".json")) == dict(
            old, id=name, missing_cells_file=f"native_banks/{scene}_ta_val_search/v4_missing_cells.json")


@pytest.fixture
def config():
    return read(PRESETS / (NAMES[0] + ".json"))


def test_protocols(config, tmp_path):
    args = SimpleNamespace(stage="evaluate", workspace=ROOT)
    with pytest.raises(ValueError, match="forbids"):
        campaign.command(args, config)
    args.stage = "plan"
    for key in ("expected_freeze_sha256", "expected_supplement_sha256"):
        with pytest.raises(ValueError, match="Changed"):
            campaign.command(args, dict(config, **{key: "0"*64}))
    doc = read(ROOT / config["freeze_config"])
    doc["frozen_sources"][next(iter(doc["frozen_sources"]))] = "0"*64
    path = tmp_path / "bad.json"
    write(path, doc)
    with pytest.raises(ValueError, match="frozen source"):
        campaign.command(args, dict(config, freeze_config=str(path), expected_freeze_sha256=sha(path)))


@pytest.mark.parametrize("overlay", [dict(scenes=[]), dict(scenes=["bund"]), dict(scenes=["itw"]*2),
                                     dict(tracks=["n00"]*2), dict(budgets=[12, 32]), dict(budgets=[32.]),
                                     dict(methods=["A5o"]*2), dict(methods=["unknown"]), dict(action="u1"),
                                     dict(cumulative_wp1_branches=True), dict(cumulative_global_branches=-1)])
def test_overlay(config, tmp_path, overlay):
    args = SimpleNamespace(stage="plan", workspace=ROOT, config=tmp_path / "overlay.json")
    write(args.config, overlay)
    with pytest.raises(ValueError):
        campaign.command(args, config)


def test_all_seed_slices_and_paired_cost(config, monkeypatch):
    doc, supplement = campaign._protocols(ROOT, config)
    config["methods"] = [s["label"] for s in supplement["methods"]]
    ctx = SimpleNamespace(driver=SimpleNamespace(paired_cost=True))
    macro = SimpleNamespace(public=task(seeds=tuple(range(8))))
    key = ("n15", "h", 0, "u3", 0)

    def miss(ctx, backend, tag, t, spec, *args, **kwargs):
        label, _, settings, *_ = spec
        size = 8 if label in campaign.BASELINES else {"Fixed-pairs": 1, "A5o-c2": 3}.get(label, 2)
        assert t.search_seeds == tuple(range(size))
        if "Fixed" in label:
            assert settings["action"] == "u3"
        raise core._CacheMissError(key)

    monkeypatch.setattr(core, "run_decision", miss)
    for method in campaign._methods(config, doc, supplement, "itw"):
        for exists in (True, False):
            backend = SimpleNamespace(load=lambda k: {} if exists else None)
            _, missing = campaign._replay(ctx, backend, None, "n15", macro, method, 32)
            assert missing == ({key} if exists else {key, (*key[:3], "u0", 0)})


@pytest.fixture
def synthetic(bank, config, monkeypatch):
    args, _, _ = bank
    # The synthetic fixture admits one history per track. Preserve all real hash checks.
    original = campaign._protocols

    def protocols(root, cfg):
        doc, supplement = original(root, cfg)
        for panel in doc["scenes"].values():
            panel["expected_histories"] = 1
        return doc, supplement

    monkeypatch.setattr(campaign, "_protocols", protocols)
    config.update(scenes=["lkf"], tracks=["n15"])
    return args, config


def test_collect_and_seals(synthetic, monkeypatch, capsys):
    args, cfg = synthetic
    cfg["methods"] = [s["label"] for s in read(ROOT / cfg["supplement_config"])["methods"]]
    monkeypatch.setattr(core.CacheOnlyBackend, "load", synthetic_cell)
    args.config = args.out.parent / "overlay.json"
    write(args.config, {k: cfg[k] for k in campaign.OVERLAY})
    main(["collect", "--workspace", str(ROOT), "--preset", cfg["id"], "--reference", str(args.reference),
          "--config", str(args.config), "--out", str(args.out), "--workers", "2"])
    result = json.loads(capsys.readouterr().out)
    assert result == read(args.out / "collect.json") == campaign.command(args, cfg)
    assert len(result["methods"]) == 15 and all(m["sealed"] for m in result["methods"])
    assert read(Path(result["manifests"]["lkf"])) == []
    for field in ("action", "decisions", "conditional_thresholds", "truth"):
        assert f'"{field}"' not in json.dumps(result)
    path = args.out / "seals_v4_campaign/lkf/B32/n15/A5o.seal.json"
    seal = core.checked(read(path), "seal_sha256")
    assert seal["supplement_sha256"] == cfg["expected_supplement_sha256"]
    seal["decisions"][0]["queries_used"] += 1
    seal.pop("seal_sha256")
    write(path, core.sealed(seal, "seal_sha256"))
    with pytest.raises(ValueError, match="Non-deterministic"):
        campaign.command(args, cfg)


@pytest.mark.parametrize("counter,limit", list(zip(campaign.COUNTERS, (4500, 2000, 4000, 12000))))
def test_quota(synthetic, monkeypatch, counter, limit):
    args, cfg = synthetic
    original = campaign._bank

    def fake_bank(root, ref, settings, workers):
        return original(root, ref, dict(settings, scene="lkf"), workers)

    monkeypatch.setattr(campaign, "_bank", fake_bank)
    cfg.update(scenes=["fzm", "itw", "lkf"], methods=["B3-Mitig"], budgets=[32, 24])
    cfg[counter] = limit
    with pytest.raises(ValueError, match="quota exceeded"):
        campaign.command(args, cfg)
    report = read(args.out / "collect.json")
    assert not report["quota"]["within_quota"] and report["total_missing"] == 3
    for path in report["manifests"].values():
        assert len(read(Path(path))) == 1
    cfg[counter] -= {"cumulative_wp1_branches": 2, "cumulative_global_branches": 3}.get(counter, 1)
    assert campaign.command(args, cfg)["quota"]["within_quota"]
