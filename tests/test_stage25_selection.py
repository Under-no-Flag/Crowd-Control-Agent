import csv
import gzip
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis.tango_paired import (
    mcnemar_exact_p, non_inferiority_verdict, tango_paired_ci,
)
from crowd_control_agent.cli import main
from crowd_control_agent.experiments import stage25_selection as stage
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome
from crowd_control_agent.provenance import read, write
from test_paper_b_v2_baselines import SyntheticAdapter, make_task

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def cfg():
    return read(ROOT / "config/experiments/presets" / (stage.ID + ".json"))


@pytest.mark.parametrize("original", ["b3_map_crn", "b4_cvar_saa"])
@pytest.mark.parametrize("case,expected", [
    ("relief", "pause"), ("rescue", "reverse"), ("hard", "u0"),
    ("new", "u0"), ("cost", "u0"), ("worse", "u0"), ("incomplete", "u0"),
])
def test_paid_schedule_and_mitigation(cfg, original, case, expected):
    adapter = SyntheticAdapter()
    task = make_task(adapter, budget=3 if case == "incomplete" else 15)
    registry = stage.builtin_method_registry(include_v4=True)
    calls = []

    def backend(hid, w, a, seed):
        calls.append((hid, w, a, seed))
        active = a == "pause"
        safe = case == "rescue" and a == "reverse"
        metric = "hard" if active and case == "hard" else "flow"
        facility = "other" if active and case == "new" else "gate"
        cost = (116 if case == "cost" else 90) if active else (125 if safe else 100)
        row = dict(facility=facility, metric=metric, grid_complete=True, threshold=100,
                   value=120 if active else 160, exceedance=not safe,
                   max_continuous_s=60 if active and case == "worse" else 40, cumulative_s=60)
        return BranchOutcome(-1 if safe else 1, cost, active or safe, facility_summaries=[row])

    strict = registry.run_method(original, task, adapter, backend)
    paid = calls.copy()
    calls.clear()
    result = registry.run_method(original + "_mitig", task, adapter, backend,
                                 soft=("flow",), rule=stage.Rule(**cfg["anchor"]))
    assert calls == paid
    if case == "relief":
        assert strict.action == "u0"
    assert result.action == expected
    assert not result.alert


@pytest.mark.parametrize("n,one,z,percent", [
    (20, True, 1.6448536269514722, 11.92),
    (46, True, 1.6448536269514722, 5.55),
    (66, True, 1.6448536269514722, 3.94),
    (66, False, 1.959963984540054, 5.50),
])
def test_zero(n, one, z, percent):
    lower, upper = tango_paired_ci(0, 0, n, one_sided=one)
    assert lower == -upper
    assert upper == pytest.approx(z*z/(n+z*z), abs=1e-14)
    assert round(100*upper, 2) == percent


def test_discordance():
    assert tango_paired_ci(7, 3, 46) == pytest.approx((-.02880745713693, .20733790270573))
    for b, c in [(1, 0), (7, 3), (46, 0), (23, 23), (0, 0)]:
        lo, hi = tango_paired_ci(b, c, 46)
        assert (lo, hi) == tuple(-x for x in reversed(tango_paired_ci(c, b, 46)))
        assert -1 <= lo <= (b-c)/46 <= hi <= 1
    assert mcnemar_exact_p(0, 0) == 1
    assert mcnemar_exact_p(1, 7) == 18/256
    for bad in [(0, 0, 0), (-1, 3, 4), (3, 3, 5), (0.1, 1, 2)]:
        with pytest.raises(ValueError):
            tango_paired_ci(*bad)


def test_gates():
    z = [0]*46
    one = [1] + z[1:]
    assert non_inferiority_verdict(z, z, z, z, [3]*46)["non_inferior"]
    for inputs in [(z, one, z, z, [3]*46), (z, z, one, z, [3]*46), (z, z, z, z, [2]*46)]:
        assert not non_inferiority_verdict(*inputs)["non_inferior"]
    with pytest.raises(ValueError):
        non_inferiority_verdict(z, z, z, z, [3])


def test_plan(cfg, tmp_path, capsys):
    main(["plan", "--preset", stage.ID])
    assert json.loads(capsys.readouterr().out)["native_runs"] == 0
    for scene in ("lkf", "bund"):
        with pytest.raises(ValueError):
            stage._validate(dict(cfg, scenes=["fzm", scene]))
    overlay = tmp_path / "overlay.json"
    write(overlay, {"budget": 33})
    with pytest.raises(SystemExit):
        main(["plan", "--preset", stage.ID, "--config", str(overlay)])


def test_misses_and_quota(cfg, tmp_path, monkeypatch):
    key = ("n15", "h", 0, "u2", 11)
    base = (*key[:3], "u0", 11)
    backend = SimpleNamespace(memory={}, load=lambda k: None)
    assert stage._missing("itw", backend, key) == {key, base}
    assert stage._missing("fzm", backend, key) == {key}
    backend.load = lambda k: {}
    assert stage._missing("itw", backend, key) == {key}
    cfg.update(tracks=["n15"], cumulative_filled_branches=4499)
    monkeypatch.setattr(stage, "_bank", lambda *a: (None, backend, {("n15", "h"): None}))
    monkeypatch.setattr(stage, "_replay", lambda *a: {s["label"]: (None, {key}) for s in cfg["methods"]})
    with pytest.raises(ValueError, match="WP1 quota exceeded"):
        stage.collect(ROOT, None, tmp_path, cfg, 1)
    assert read(tmp_path / "collect.json")["projected_wp1"] == 4501
    assert read(tmp_path / "missing_cells_itw.json") == [stage.core.cell_dict(key)]
    cfg.update(cumulative_filled_branches=4498)
    assert stage.collect(ROOT, None, tmp_path, cfg, 1)["wp1_within_quota"]


def test_evaluation(cfg, tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="Incomplete"):
        stage.evaluate(ROOT, tmp_path, tmp_path, cfg)
    cfg["methods"] = cfg["methods"][2:5]
    data = {}
    for scene, n in stage.COUNTS.items():
        panel = cfg["panels"][scene]
        aid = next(iter(panel["hurdles"]))
        actions = {a: [500, True, [], []] for a in panel["hurdles"]}
        actions["u0"] = [1000, False, [], []]
        histories = {str(i): dict(menu=[], truth=[dict(seed=1, actions=actions)]) for i in range(n)}
        data[scene] = dict(histories=histories)
        truth = tmp_path / f"{scene}_ta_val_truth/truth_evaluation.json"
        write(truth, dict(results={h: dict(truth_state=dict(features={"stock": 8})) for h in histories}))
        panel["truth"] = stage.sha(truth)
    monkeypatch.setattr(stage.track_a_projection, "project", lambda *_: gzip.compress(json.dumps(data).encode()))
    for scene, tag, spec in stage.product(cfg["scenes"], cfg["tracks"], cfg["methods"]):
        if spec["label"] == "A5o" and scene == "itw" and tag == "n00":
            continue
        aid = next(iter(cfg["panels"][scene]["hurdles"]))
        decision = dict(method_id=spec["method_id"], action="u0", queries_used=20,
                        conditional_thresholds=dict(action=aid, thresholds={"stock": [7, 8]}))
        rows = [dict(history_id=h, decision=decision, solver_wall_s=4 if spec["label"] == "A4a" else 1,
                     budget=32, queries_used=20, **stage.AUDIT) for h in data[scene]["histories"]]
        stage._seal(tmp_path, cfg, scene, tag, spec, rows)
        stage._seal(tmp_path, cfg, scene, tag, spec, [dict(r, solver_wall_s=5) for r in rows])
    with pytest.raises(ValueError, match="Incomplete"):
        stage.evaluate(ROOT, tmp_path, tmp_path, cfg)
    cfg["allow_partial_eval"] = True
    result = stage.evaluate(ROOT, tmp_path, tmp_path, cfg)
    assert result["skipped_methods"] == ["A5o"]
    assert result["files"]["stage25_methods.csv"]["rows"] == 144
    with (tmp_path / "eval/stage25_paired_tango.csv").open(encoding="utf-8-sig") as f:
        paired = list(csv.DictReader(f))
    assert len(paired) == 2
    assert all(r["n"] == "46" and r["non_inferior"] == "True" for r in paired)
    with (tmp_path / "eval/stage25_methods.csv").open(encoding="utf-8-sig") as f:
        assert all(int(r["EIR"]) == (int(r["n"]) if r["delivery"] == stage.CONDITIONAL else 0)
                   for r in csv.DictReader(f))
    cfg.update(methods=[m for m in cfg["methods"] if m["label"] != "A5o"], allow_partial_eval=False)
    assert not stage.evaluate(ROOT, tmp_path, tmp_path, cfg)["skipped_methods"]


@pytest.mark.parametrize("method", ["b3_map_crn_mitig", "b4_cvar_saa_mitig"])
def test_hard_alert_and_world_veto(cfg, method):
    adapter = SyntheticAdapter()
    task = make_task(adapter, budget=16)
    registry = stage.builtin_method_registry(include_v4=True)

    def run(all_hard):
        def backend(hid, w, a, seed):
            hard = all_hard or w == 3 and a != "u0"
            event = dict(facility="gate", metric="density" if hard else "flow",
                         threshold=100, value=150 if a == "u0" else 110, exceedance=True,
                         grid_complete=True, max_continuous_s=30, cumulative_s=30)
            return BranchOutcome(1, 100, a != "u0", facility_summaries=[event])
        return registry.run_method(method, task, adapter, backend, soft=("flow",),
                                   rule=stage.Rule(**cfg["anchor"]))

    assert run(True).alert
    mixed = run(False)
    assert not mixed.alert
    assert mixed.action == ("u0" if method.startswith("b4") else "broadcast")


def test_shared_public_macro():
    adapter = SyntheticAdapter()
    public = stage.replace(make_task(adapter), certification_seeds=())
    cache = stage._HistoryMacro(adapter, public)
    for orders in (1, 2, 1):
        task = stage.replace(public, search_seeds=public.search_seeds[:1 + orders])
        cache.predict_macro(task, task.pool[0], task.actions[0])
    assert len(adapter.macro_calls) == 1


def test_immutable_seal(cfg, tmp_path):
    args = (tmp_path, cfg, "fzm", "n15", cfg["methods"][0])
    row = dict(history_id="h", paid_keys=[(0, "u0", 17)], decision=dict(wall_s=1, action="u0"))
    stage._seal(*args, [row])
    row["decision"]["wall_s"] = 2
    stage._seal(*args, [row])
    row["decision"]["action"] = "u1"
    with pytest.raises(ValueError, match="Non-deterministic"):
        stage._seal(*args, [row])
