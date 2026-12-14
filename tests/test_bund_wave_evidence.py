"""No native simulation. Inspect timing and invalid-group boundaries in memory."""
from copy import deepcopy

import numpy as np
import pytest

from crowd_control_agent.analysis.bund_waves import _before, before_second_wave, persistence_diagnostics
from crowd_control_agent.evaluation.waterfront.measures import SAMPLES
from crowd_control_agent.provenance import digest, read, write
from crowd_control_agent.simulation.waterfront.crossing import MENU


def config():
    return read("config/experiments/waterfront/bund_v2041_r3c.json")


def test_early_flow_uses_only_completed_passages_and_strict_excess():
    cfg = dict(config(), service_reference_60s={"N": 1})
    samples = np.empty(0, dtype=SAMPLES)
    cutoff = 320 * 5

    def report(finish):
        passages = [(0, "N", 0, cutoff - 20, cutoff - 10), (1, "N", 1, cutoff - 15, finish)]
        return _before(samples, np.empty(0, dtype=int), {"floor": 1}, passages,
                       dict(fps=5, prefix=30), 320, cfg)

    assert report(cutoff - 1)["early_excess"]
    assert report(cutoff - 1)["early_peak"] == 2
    assert not report(cutoff)["early_excess"]
    assert report(cutoff + 1)["early_peak"] == 1


def test_prefix_fingerprint_ignores_row_order_and_grid_test_separates_floors():
    data = np.zeros(330, dtype=SAMPLES)
    data["frame"] = np.repeat(154 + 5 * np.arange(10), 33)
    data["idx"] = np.tile(np.arange(33), 10)
    floors = np.ones(len(data), dtype=int)

    def report(x, loc):
        return _before(x, loc, {"first": 1, "second": 2}, [], dict(fps=5, prefix=30), 320, config())

    ref = report(data, floors)
    assert ref["early_excess"] and ref["early_density_s"] == 10
    assert report(data[::-1], floors) == ref
    floors[::33] = 2
    assert not report(data, floors)["early_excess"]


def test_complete_manifest_required_for_native_readback(tmp_path):
    plan = dict(protocol=config(), jobs={"w0/u0": "expected"})
    write(tmp_path / "probe_plan.json", plan)
    write(tmp_path / "results.json", dict(plan_sha256=digest(plan), branches={}))
    with pytest.raises(ValueError, match="complete evaluated"):
        before_second_wave(tmp_path)


def test_sensitivity_keeps_all_members_and_preserves_protocol():
    rows = {f"w{i}/{arm}": dict(peak_ratio=0.5, density_s=10, spill_s=0, clean=True,
                                 outside=0, alive=0, cycles_both=2, travel_s=100, effective=True)
            for i in range(4) for arm in MENU}
    cfg = config()
    original = deepcopy((cfg, rows))
    result = persistence_diagnostics(rows, range(4), cfg, [10, 11])
    assert result[10]["regime"] == "IV-a" and result[11]["regime"] == "0"
    assert (cfg, rows) == original
    for invalid in [[0], [True], [10, 10], [2.5]]:
        with pytest.raises(ValueError, match="integer"):
            persistence_diagnostics(rows, range(4), cfg, invalid)
    rows["w3/u2"]["clean"] = False
    with pytest.raises(ValueError, match="Unqualified"):
        persistence_diagnostics(rows, range(4), cfg, [10])
