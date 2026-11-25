from pathlib import Path
import sys
import ast

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paper_b_b5_network import entrance_step, region_step


def test_reopening_preserves_walkers_and_arrivals_keep_their_origin():
    links = {("A", "C"): 0, ("B", "C"): 0}
    caps = {"A": (0, 10), "B": (0, 10), "C": (2, 10)}
    first = entrance_step({"A": 4, "B": 2, "C": 0}, links, {"A": 1},
                          {("A", "C"): 4, ("B", "C"): 2}, {}, {"A": 1}, caps)
    assert first.queues == {"A": 0, "B": 0, "C": 0}
    assert first.in_transit == {("A", "C"): 4, ("B", "C"): 2}
    caps["A"] = caps["B"] = (10, 10)
    next_step = entrance_step(first.queues, first.in_transit, {"A": 1}, {},
                              {("A", "C"): 1, ("B", "C"): 2}, {}, caps)
    assert next_step.admitted == {"A": 1, "B": 0, "C": 2}
    assert next_step.queues["C"] == 1
    assert next_step.in_transit == {("A", "C"): 3, ("B", "C"): 0}
    with pytest.raises(ValueError, match="More arrivals"):
        entrance_step(first.queues, first.in_transit, {}, {}, {("B", "C"): 3}, {}, caps)


def test_adjacent_entrances_allow_same_interval_transfer_without_extra_population():
    link = ("north", "east")
    step = entrance_step({"north": 2, "east": 0}, {link: 0}, {}, {link: 2}, {link: 2},
                         {}, {"north": (0, 4), "east": (4, 1)})
    assert step.in_transit[link] == 0
    assert step.admitted["east"] == step.queues["east"] == 1
    with pytest.raises(ValueError, match="Unregistered"):
        entrance_step(step.queues, {link: 0}, {}, {("east", "north"): 1}, {}, {},
                      {"north": (4, 4), "east": (4, 4)})


def test_region_inventory_changes_only_at_boundaries_including_the_external_boundary():
    regions = {"floor": 5, "passage": 2, "buffer": 0}
    assert region_step(regions, {}) == regions
    assert region_step(regions, {("outside", "floor"): 2, ("floor", "passage"): 1,
                                 ("passage", "buffer"): 1, ("passage", "outside"): 1}) == {
        "floor": 6, "passage": 1, "buffer": 1}
    with pytest.raises(ValueError, match="Invalid crossing"):
        region_step(regions, {("bypass_inventory", "floor"): 1})
    with pytest.raises(ValueError, match="Invalid crossing"):
        region_step(regions, {("floor", "buffer"): float("nan")})


def test_permit_before_switch_can_cross_physical_section_after_switch():
    pytest.importorskip("msvcrt")
    from run_paper_b_b5_conservation_retest import regional_series

    names = ["lower", "upper", "7", "outside"]
    kernel = np.zeros((4, 4, 4))
    kernel[2, 0, 2] = kernel[3, 2, 1] = 1
    result = regional_series({"cutoff_s": 1, "initial_per_level": 2},
                             {"edges": [[7, 0]], "permits_from_start": [[1], [0], [0], [0]]},
                             names, {(7, 0): kernel}, horizon=3)
    assert result["physical"] == [[1, 2, 1], [1, 3, 0], [1, 3, 0]]
    assert result["permit_as_floor_crossing"] == [[1, 3, 0]] * 3


def test_original_modes_reproduce_the_frozen_experiment_two_queue_trajectories():
    pytest.importorskip("msvcrt")
    from predict_paper_b_b5_network import simulate
    from run_paper_b_b5_network import LEGACY, cells, key, load, locations

    frozen = LEGACY.output / "predictions.json"
    tasks = list(cells("evaluation"))
    if not frozen.exists() or not all((locations(c)[0]/"effective_config.json").exists() for c in tasks):
        pytest.skip("The optional original native experiment is not on this machine")
    calibration = load(LEGACY.output/"calibration.json")
    curves = {ast.literal_eval(k): {int(t):p for t,p in v.items()} for k,v in calibration["delay_mass"].items()}
    routing = [{ast.literal_eval(k):v for k,v in g.items()} for g in calibration["routing"]]
    expected = load(frozen)
    for cell in tasks:
        for mode, old in expected[key(cell)].items():
            prediction = simulate(cell, mode, curves, routing)
            assert [list(edge) for edge in prediction["edges"]] == old["edges"]
            np.testing.assert_allclose(prediction["queue_before_service"], old["queue_before_service"], rtol=0, atol=1e-10)
