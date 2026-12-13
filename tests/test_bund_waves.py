"""Input and classification tests. No native simulator or external archive needed."""
from copy import deepcopy
from itertools import product
from pathlib import Path

import pytest

from crowd_control_agent.evaluation.waterfront.crossing import classify
from crowd_control_agent.experiments.waterfront import waves
from crowd_control_agent.experiments.waterfront.compatibility import previous_crossing
from crowd_control_agent.experiments.waterfront.crossing import HERE, validate
from crowd_control_agent.provenance import read, sha, write
from crowd_control_agent.simulation.waterfront import crossing

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "config/experiments/waterfront"
PARENT = PROTOCOL / "bund_v2041_r3b.json"
CFG = read(PROTOCOL / "bund_v2041_r3c.json")


def registration(name):
    return read(ROOT / "config/experiments/presets" / (name + ".json"))


def test_policies_and_thresholds_bound_to_previous_protocol():
    waves.verify_parent(CFG, PARENT)
    for key in ("persistence_s", "controls_s", "follow_up_s", "service_reference_60s",
                "resource_units", "model_sha256", "engine_sha256", "parent_protocol_sha256"):
        with pytest.raises(ValueError):
            waves.verify_parent({**CFG, key: None}, PARENT)
    with pytest.raises(ValueError):
        validate(registration("wa01"), CFG)
    with pytest.raises(ValueError):
        validate(registration("wa02"), read(PARENT))


@pytest.mark.parametrize("preset", ["waval", "wa02", "wa32", "wa33"])
def test_wave_manifests_are_time_ordered_and_paired(preset):
    obj = registration(preset)
    validate(obj, CFG)
    initial = [{"sentinel": 1}]
    for pair, total in zip(obj["waves"], obj["worlds"]):
        rows = waves.roster(initial, pair)
        split = len(initial) + sum(pair[0][:2])
        assert rows[:split] == crossing.roster(initial, pair[0])
        assert len(rows) == len(initial) + sum(total[:2])
        for phase, subset in zip(pair, [rows[1:split], rows[split:]]):
            east, west, start, stop = phase
            assert sorted(r["origin"] for r in subset) == ["east"] * east + ["west"] * west
            assert all(150 + 5 * start <= r["at"] < 150 + 5 * stop for r in subset)
        assert initial == [{"sentinel": 1}]
        assert total[3] + 118.04 / 1.25 + 30 < CFG["controls_s"]


def test_factorial_membership_no_relabelled_or_duplicated_world():
    pool = registration("wa32")
    to_keys = lambda w: {(tuple(a), tuple(b)) for a, b in w}
    heads = {tuple(a) for a, _ in pool["waves"]}
    tails = {tuple(b) for _, b in pool["waves"]}
    assert len(heads) == 4 and len(tails) == 8
    assert pool["groups"] == {"afterflow": list(range(32))}
    assert to_keys(pool["waves"]) == set(product(heads, tails))
    assert not to_keys(pool["waves"]) & to_keys(registration("wa02")["waves"])
    assert not pool["included_in_main_denominator"] and not pool["formal_benchmark_allowed"]


@pytest.mark.parametrize("case", ["length", "overlap", "type", "count", "direction", "duration",
                                  "missing", "model", "extension", "unregistered"])
def test_reject_inconsistent_waves(case):
    obj = registration("wa02")
    first = obj["waves"][0]
    if case == "length":
        first.pop()
    elif case == "overlap":
        first[0][3] = first[1][2] + 1
    elif case == "type":
        first[1][1] = float(first[1][1])
    elif case == "count":
        obj["worlds"][0][0] += 1
    elif case == "direction":
        first[0][0] += first[1][0]
        first[1][0] = 0
    elif case == "duration":
        first[1][2] += 1
    elif case == "missing":
        obj["waves"].pop()
    elif case == "model":
        obj["navigation"] = "lower50"
    elif case == "extension":
        first[1][3] += 1
    else:
        obj["guess"] = True
    with pytest.raises(ValueError):
        validate(obj, CFG)


def test_lower_pool_changes_the_full_heaviest_level_for_every_lead_wave():
    high = registration("wa32")
    low = registration("wa33")
    assert low["groups"] == {"low_afterflow": list(range(32))}
    assert high["seed"] == low["seed"] and low["navigation"] == high["navigation"]
    shared, fresh = [], []
    for (a, b), (c, d) in zip(high["waves"], low["waves"], strict=True):
        assert a == c and b[2:] == d[2:] == [320, 440]
        if sum(b[:2]) == 144:
            assert b[:2] == [4 * v for v in d[:2]]
            fresh.append((tuple(c), tuple(d[:2])))
        else:
            assert b == d
            shared.append((tuple(c), tuple(d[:2])))
    assert len(set(shared)) == 24
    assert len(set(fresh)) == 8
    assert set(fresh) == set(product({a for a, _ in shared}, [(12, 24), (24, 12)]))
    assert all(w not in registration("wa02")["waves"] for w in low["waves"])


def test_old_manifest_replay_requires_exact_inputs_and_code(tmp_path):
    key = HERE.relative_to(ROOT).as_posix()
    old = dict(sources={key: "80cd57a89323bbaa2ffffcb22665d40558ff30643838c861f96063905f6c97d1"},
               preset=registration("wcd"), jobs={"w1/u0": "a"}, protocol=read(PARENT))
    write(tmp_path / "probe_plan.json", old)
    plan = dict(old, sources={key: sha(HERE)})
    assert previous_crossing(plan, tmp_path) == old
    for change in (dict(jobs={"w1/u0": "b"}), dict(preset=registration("wa02")),
                   dict(sources={key: "other"}), dict(protocol=CFG)):
        bad = {**deepcopy(plan), **change}
        assert previous_crossing(bad, tmp_path) == bad


def test_iv_a_requires_every_single_arm_to_exceed_in_the_full_panel():
    base = dict(peak_ratio=0.4, density_s=10, spill_s=0, clean=True, outside=0, alive=0,
                cycles_both=2, travel_s=100, effective=True)
    rows = {f"w{i}/{arm}": dict(base) for i in range(32) for arm in crossing.MENU}
    def report():
        return classify(rows, list(range(32)), CFG)

    assert set(report()["sensitivity"].values()) == {"IV-a"}
    rows["w31/west40"]["density_s"] = 9
    assert report()["diagnostic"]["regime"] == "IV-b"
    rows["w31/west40"]["clean"] = False
    assert not report()["qualified"] and report()["diagnostic"] is None
