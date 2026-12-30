"""Synthetic Gate 5 only. Never open a validation or truth archive in this suite."""

import csv
import json
from dataclasses import replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import paper_b_gate5_bund_v4 as g
from crowd_control_agent.provenance import read, sha, write

ROOT = Path(__file__).resolve().parents[1]
CFG = g.gate._preset(ROOT, g.BENCHMARK)


def test_plan_cli(tmp_path, capsys):
    out = tmp_path / "plan"
    main(["plan", "--workspace", str(ROOT), "--preset", g.BENCHMARK,
          "--reference", str(ROOT / "out"), "--out", str(out)])
    plan = json.loads(capsys.readouterr().out)
    assert plan["alignment"]["upstream_v4"]["freeze_sources_verified"] == 8
    assert plan["alignment"]["v5_sources_verified"] == 4
    assert plan["ranked"] == 20 and plan["native_runs"] == 0 and not out.exists()
    assert plan["scene_id"] == "bund_v2041_v4_track_a_v1"


def test_names_and_v4_panel():
    frozen, _, spec, _ = g._registration(ROOT, CFG)
    names = g._names(g.report.load_contract(ROOT))
    assert len(names) == len(set(names.values())) == 21
    assert names["V5"] == "PhysRes-Active"
    assert names["A5o"] == "PhysRes-Active (One-Shot Confirmation)"
    assert names["V5a"] == "PhysRes-Active (No Dead-Arm)"
    assert names["A4a"] == "PhysRes-Active (Fixed Radius r=2.0)"
    assert names["Oracle"] == "Omniscient Oracle"
    assert spec["actions"] == ["u0", "u1", "u2", "u3", "u4", "u5"]
    assert spec["hurdles"] == dict(u1=120, u2=240, u3=240, u4=360, u5=360)
    assert "east40" in frozen["scenes"]["bund"]["actions"]
    rule = g.Rule(**frozen["evaluation_system"]["modes"]["M-Mitig"])
    actions = {a: [640, True, [], []] for a in spec["actions"]}
    actions["u0"][0] = 1000
    actions["u5"][0] = 639
    pairs, opp = g.gate._panel([dict(seed=i, actions=actions) for i in range(5)], spec, "Tax-S", rule)
    assert opp and not pairs["u4"][1].feasible and pairs["u5"][1].feasible


@pytest.mark.parametrize("key", ["ledger", "freeze_v1_config", "freeze_config", "v5_freeze_config",
                                  "addendum_config", "model", "contract"])
def test_tampered_input_fails_before_unsealing(monkeypatch, key):
    original = Path.open
    target = ROOT / CFG[key]

    def changed(path, *args, **kwargs):
        if path == target:
            return original(ROOT / "pyproject.toml", *args, **kwargs)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", changed)
    with pytest.raises(ValueError, match="mismatch|Changed"):
        g._registration(ROOT, CFG)


@pytest.mark.parametrize("dest", ["native_banks", "out"])
def test_reject_output_in_custody(dest):
    args = SimpleNamespace(stage="evaluate", workspace=ROOT, reference=ROOT / "out", out=ROOT / dest / "unsafe")
    with pytest.raises(ValueError, match="separate"):
        g.command(args, CFG)


def test_release_lock_and_binding_are_isolated(tmp_path, monkeypatch):
    src, out = tmp_path / "search", tmp_path / "report"
    src.mkdir()
    binding = tmp_path / "validation/model_binding.json"
    write(binding, {"model": "test"})
    ctx = g._Stage(tmp_path, src, {"search_archive": "search", "val_bank_archive": "validation"},
                   {}, {}, {}, {}, {}, 1, 1, None, None)
    worker = object()
    tasks = {}
    backend = SimpleNamespace(tasks=tasks)

    def release(stage, supplied, *, proxy_worker):
        assert proxy_worker is worker and supplied is tasks
        assert stage.out == out / "bund_v4_ta_gate5"
        view = stage.path("search_archive")
        with g.exclusive(view):
            assert (stage.out / "experiment.lock").is_file()
            assert (view / "cache") == src / "cache"
            assert (replace(stage, out=view).out / "model_binding.json") == binding
            write(stage.out / "release.json", {"synthetic": True})

    monkeypatch.setattr(g.core, "release", release)
    monkeypatch.setattr(g, "_verify_release", lambda doc, audit: None)
    g._release(ctx, backend, out, {}, worker)
    assert not list(src.iterdir())


@pytest.mark.parametrize("label", ["V5", "V5a"])
def test_v5_reserved_search_stream_and_cell_hashes(label):
    task = SimpleNamespace(history_id="h", actions=g.bund.ACTIONS_V4, search_seeds=tuple(range(10, 18)))
    method = dict(label=label, method_id="ours_physres_active_v5", reserved_confirm_orders=2)
    decision = dict(method_id=method["method_id"], action="u3", queries_used=1, regime_estimate=None,
                    certified_baseline=False, alert=False)
    row = dict(history_id="h", budget=12, queries_used=1, paid_keys=[[0, "u3", 12]],
               cell_hashes=["expected"], decision=decision, **g.AUDIT)
    backend = SimpleNamespace(load=lambda key: {"cell_sha256": "expected"})
    g._audit_row(row, task, 12, method, backend, "n00", {})
    with pytest.raises(ValueError, match="Non-search seed"):
        g._audit_row(dict(row, paid_keys=[[0, "u3", 13]]), task, 12, method, backend, "n00", {})
    with pytest.raises(ValueError, match="Search receipt"):
        g._audit_row(dict(row, cell_hashes=["changed"]), task, 12, method, backend, "n00", {})


def test_channel_summary_720_branches(tmp_path):
    histories = {f"h{i}": dict(final_evaluation_seeds=list(range(5))) for i in range(24)}
    ctx = SimpleNamespace(path=lambda key: tmp_path, histories=histories)
    files = {}
    for hid in histories:
        for oi in range(5):
            name = f"truth_scores/{hid}/o{oi}.json"
            diagnostics = g.bund.real_v4.channel_diagnostics([("p", "N", 0, 0, 10)] if oi else [])
            order = dict(history_id=hid, seed=oi, zone_metrics={
                a: dict(channel_diagnostics=diagnostics) for a in g.bund.ACTIONS_V4
            })
            write(tmp_path / name, order)
            files[name] = sha(tmp_path / name)
    index = tmp_path / "truth_evaluation.json"
    write(index, dict(files=files))
    audit = {"truth": sha(index)}
    result = g._channel_summary(ctx, audit)
    assert result["branches"] == 720 and result["S"]["u5"]["branches"] == 120
    assert result["N"]["u0"]["metrics"]["crossing_time_s.max"]["n_known"] == 96
    assert result["S"]["u1"]["metrics"]["last_finish_s"]["mean"] is None
    write(tmp_path / "truth_scores/h0/o0.json", {})
    with pytest.raises(ValueError, match="Changed archive file"):
        g._channel_summary(ctx, audit)


def _synthetic():
    data = {}
    for i in range(24):
        actions = {a: [1000, True, [], []] for a in g.bund.ACTIONS_V4}
        if i < 12:
            actions["u5"][0] = 500
        elif i < 18:
            actions["u3"][0] = 500
        elif i < 21:
            for a in actions:
                actions[a] = [1000, True, [["40/spillback_people", 5, 4, False, 10, 10]], []]
        data[f"h{i:02}"] = ({"x": 2}, [dict(seed=j, actions=actions) for j in range(5)])

    def groups():
        for tag, budget, label in product(g.TRACKS, g.core.BUDGETS, g.LABELS):
            conditional = dict(action="u5", thresholds={"x": [2, 3]}) if label == "V5" else None
            decision = dict(action="u3" if label == "V5a" else "u0", conditional_thresholds=conditional)
            yield tag, budget, label, {h: dict(queries_used=0, decision=decision) for h in data}

    return data, groups()


def _synthetic_release(out, histories):
    provenance = dict(freeze_sha256=g.core.EXPECTED, seals={}, cache_sha256="c", truth_sha256="t",
                      validation_sha256="v", b5_sha256="b", preset_sha256="p")
    audit = dict(baseline={}, cache="c", truth="t", bank="v", checkpoint="b", preset="p", histories=histories)
    release = dict(provenance=provenance, labels=dict.fromkeys(histories), primary_budget=32,
                   bootstrap_resamples=10000, bootstrap_seed=20261215,
                   proxy_fidelity={
                       "metrics": {"Pretrained-DeepEns": dict.fromkeys(["0", "8", "16", "24"], {"n_total": 4608})},
                       "sample_indices": {h: list(range(24)) for h in histories},
                   })
    write(out / "audit.json", audit)
    write(out / g.FILES[0], g.core.sealed(release, "release_sha256"))


def test_all_tables_exact_pairs_and_independent_readback(tmp_path, capsys):
    frozen, _, spec, _ = g._registration(ROOT, CFG)
    names = g._names(g.report.load_contract(ROOT))
    system = frozen["evaluation_system"]
    data, groups = _synthetic()
    truth = {}
    _synthetic_release(tmp_path, sorted(data))
    tables = g._tables(data, groups, spec, system, names, truth)
    counts = g._write_tables(tmp_path, tables, names)
    assert counts == {"summary.csv": 3528, "decisions.csv.gz": 84672, "paired.csv": 2128}
    for tax in ("Tax-S", "Tax-H"):
        panel = truth[tax]
        assert (panel["opportunity"], panel["regime0"], panel["infeasible_all_actions"]) == (18, 3, 3)
        assert panel["u0_hard"] == 3 and panel["histories"]["h00"]["feasible_actions"] == ["u5"]
        assert panel["exclusive_opp_counts"]["u3"] == 6
        assert panel["best_fixed_measure_coverage"] == 12 / 18 and panel["switching_coverage_gain"] == 6 / 18
    write(tmp_path / "truth_panel_audit.json", truth)
    manifest = g._manifest(tmp_path, CFG, counts)
    write(tmp_path / "manifest.json", manifest)
    with (tmp_path / "paired.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert {r["comparator_internal_label"] for r in rows} == set(g.RANKED) - {"V5"}
    assert {r["taxonomy"] for r in rows} == {"Tax-S", "Tax-H"}
    vs_u0 = [r for r in rows if r["comparator_internal_label"] == "u0" and r["outcome"] == "feasible"]
    assert len(vs_u0) == 28 and all(float(r["mcnemar_p_two_sided"]) == 2 / 2**12 for r in vs_u0)
    main(["report", "--workspace", str(ROOT), "--preset", g.BENCHMARK, "--out", str(tmp_path),
          "--reference", str(ROOT / "out")])
    assert json.loads(capsys.readouterr().out)["rows"] == counts
    assert manifest == g._manifest(tmp_path, CFG, counts)

    # Even if a file digest is replaced in the manifest, the values must still reproduce.
    for name, field, message in [("summary.csv", "n_evaluated", "Summary mismatch"),
                                 ("paired.csv", "mcnemar_p_two_sided", "McNemar mismatch")]:
        path = tmp_path / name
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        rows[0][field] = "0.0000000000001"
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            g._writer(stream, rows[0]).writerows(rows)
        with pytest.raises(ValueError, match="Archive digest"):
            g.readback(tmp_path, CFG, system, names)
        write(tmp_path / "manifest.json", g._manifest(tmp_path, CFG, counts))
        with pytest.raises(ValueError, match=message):
            g.readback(tmp_path, CFG, system, names)
        if name == "summary.csv":
            rows[0][field] = "24"
            with path.open("w", encoding="utf-8-sig", newline="") as stream:
                g._writer(stream, rows[0]).writerows(rows)
            assert sha(path) == manifest["files"][name]
            write(tmp_path / "manifest.json", manifest)
