from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paper_b_b5_network import delay_kernel, gate_step, limits, region_step


def test_waiting_at_gate_uses_the_constraining_supply_and_keeps_the_remainder():
    assert gate_step(4, 3, 1, 2, 4, 3) == (3, 3)
    assert gate_step(4, 3, 1, 2, 0, 6) == (0, 6)
    with pytest.raises(ValueError):
        gate_step(2, 0, 1, 4, 2, 2)


def test_person_travelling_to_another_entrance_remains_in_the_bypass_stock():
    people = {"upstream": 12, "bypass": 0, "neighbor": 0}
    first = region_step(people, {("upstream", "bypass"): 7})
    assert first == {"upstream": 5, "bypass": 7, "neighbor": 0}
    final = region_step(first, {("bypass", "neighbor"): 5, ("neighbor", "outside"): 1})
    assert final == {"upstream": 5, "bypass": 2, "neighbor": 4}
    with pytest.raises(ValueError):
        region_step(first, {("bypass", "neighbor"): 8})


def test_censored_walking_times_keep_the_unarrived_tail():
    assert delay_kernel([(2, True), (3, False), (4, True), (5, False)]) == pytest.approx({2: 0.25, 4: 0.375})
    assert delay_kernel([(5, False)]) == {}


@pytest.mark.parametrize("mode,expected", [("two_way", [6000,6000]), ("metered",[1,1]),
                          ("up_only",[6000,0]), ("down_only",[0,6000]), ("closed",[0,0])])
def test_posted_limits_apply_only_to_the_intervened_direction_and_window(mode, expected):
    cfg=dict(cutoff_s=10,control_s=20,study_channel=7,initial_per_level=3000)
    spec=dict(metered_slots_per_edge_s=1,receiving_slots_per_edge_s=4)
    assert [limits("bund",cfg,spec,mode,10,7,s)[0] for s in (0,1)] == expected
    assert all(limits("bund",cfg,spec,mode,t,edge,s)==(6000,4)
               for t,edge in ((9,7),(30,7),(15,8)) for s in (0,1))
