import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from check_paper_b_residual_l0 import evaluate, feasible_holds, people


def test_destination_ledger_keeps_fractional_cohort_mass():
    target, adjacent, upstream = people(15, Fraction(1, 2), 30)
    assert (target, adjacent, upstream) == (Fraction(255, 2), Fraction(185, 2), 45)
    assert target + adjacent + upstream == 265


def test_action_feasible_at_equality_and_lost_one_person_later():
    assert feasible_holds(36) == [29]
    assert feasible_holds(37) == []


def test_one_sided_overflow_and_paired_benefit():
    results = evaluate()
    assert results["B22"]["unpaired_upper_change"] == 0
    assert results["B22"]["paired_change_bounds"] == [-30, -30]
    rates = results["B9_B12"]
    assert rates["overflow_at_240s"]["first_witness_s"] is None
    assert rates["overflow_at_300s"]["first_witness_s"] == 241
    assert not rates["uncertain_overflow_at_300s"]["certified_overflow"]
