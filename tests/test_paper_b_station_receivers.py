from copy import deepcopy
from dataclasses import fields
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from paper_b_station_policy import HallReport, acceptable, dispatch
from run_paper_b_station_receivers import PRESET, read, validate


def test_only_released_counts_can_dispatch():
    cfg = read(PRESET)
    reports = [HallReport(28,30,10,10),HallReport(29,31,5,27)]
    assert dispatch("field_dispatch",30,30,cfg["policy"],reports) is None
    assert dispatch("field_dispatch",35,30,cfg["policy"],reports)=="east"
    assert dispatch("open_west",29,30,cfg["policy"],reports) is None
    assert {f.name for f in fields(HallReport)}=={"observed_at","available_at","west","east"}


def test_refuse_extra_directional_inputs_and_repeated_order():
    cfg = read(PRESET)
    validate(cfg)
    for key in ("booked","destination_totals"):
        with pytest.raises(ValueError):
            validate({**cfg,key:[12,0]})
        with pytest.raises(ValueError):
            validate({**cfg,"policy":{**cfg["policy"],key:12}})
    reused = deepcopy(cfg)
    reused["reference"]["seeds"] = cfg["design"]["seeds"]
    with pytest.raises(ValueError):
        validate(reused)


def test_peak_transfer_blocks_a_service_gain():
    limits = read(PRESET)["screen"]
    usual = dict(approach_person_s=100, peak=[18,20],stair_peak=[10,14], completed=20)
    improved = {**usual,"approach_person_s":95}
    assert acceptable(improved,usual,limits)
    for change in ({"peak":[22,14]},{"stair_peak":[10,18]},{"completed":19}):
        assert not acceptable({**improved,**change},usual,limits)


def test_balanced_pressure_needs_three_separate_inspections():
    rules = read(PRESET)["policy"]
    samples = [HallReport(28,30,14,14),HallReport(33,35,12,15),HallReport(38,40,13,14)]
    assert dispatch("sustained_dispatch",35,30,rules,samples) is None
    assert dispatch("sustained_dispatch",40,30,rules,samples)=="east"
    assert dispatch("sustained_dispatch",40,30,rules,[samples[0],samples[2]]) is None
    assert dispatch("field_dispatch",40,30,rules,samples) is None
