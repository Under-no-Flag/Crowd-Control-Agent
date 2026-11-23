import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paper_b_multicamera_match import CameraCell, match_cameras


def test_zero_is_observed_but_missing_or_delayed_is_not_zero():
    zero = CameraCell("a", 1, 3, "positive", "crossings", 3, True, 0)
    missing = replace(zero, valid=False, value=None)
    late = replace(zero, available_at_s=4)
    compare = lambda a,b: match_cameras(a,b,issue_s=3,widths={zero.key:0})
    assert compare([zero],[zero])["accepted"]
    assert not compare([missing],[missing])["accepted"]
    assert compare([zero],[missing])["unmatched_masks"] == 1
    assert compare([zero],[late])["unmatched_masks"] == 1
    assert not compare([late],[late])["accepted"]


def test_different_cameras_directions_and_windows_cannot_cancel():
    k = CameraCell("a", 1, 3, "positive", "crossings", 3, True, 1)
    a = [k, replace(k,camera="b"), replace(k,metric="negative"), replace(k,first_s=2)]
    b = [replace(x,value=0 if i%2==0 else 2) for i,x in enumerate(a)]
    result = match_cameras(a,b,issue_s=3,widths={x.key:0 for x in a})
    assert result["common"] == 4 and not result["accepted"]
    result = match_cameras(a,b,issue_s=3,widths={x.key:1 for x in a})
    assert result["accepted"]


def test_explicit_units_causality_and_duplicate_cells():
    sample = CameraCell("a",1,3,"speed","m/s",3,True,0.7)
    for corrupt in ([replace(sample,unit="km/h")], [replace(sample,available_at_s=2)], [sample,sample]):
        with pytest.raises(ValueError):
            match_cameras([sample],corrupt,issue_s=3,widths={sample.key:0.1})
