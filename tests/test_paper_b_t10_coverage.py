import itertools
import sys
from pathlib import Path
from random import Random

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from analyze_paper_b_t10_risk import disagreement_bound,one_sided,quantify
from decide_paper_b_t10_coverage import select_cuts
from diagnose_paper_b_t10_certificates import shortest_witness
from experiment_paper_b_native_action_budget import certificate


def test_calibration_only_selects_exact_common_counts_and_freezes_ties():
    rows=[dict(method=m,budget=14,action=a,quality=q) for m,actions in
          [("boundary",["u","u","u","u"]),("stratified",["u",None,"u",None])]
          for a,q in zip(actions,[.1,.2,.2,.8])]
    s=select_cuts(rows,["none",.1,.2,.8,"natural"],14,3)
    assert s["nominal_cuts"] is None and s["selected_count"]==1
    assert s["selected_cuts"]=={"boundary":.1,"stratified":.1}


def test_zero_disagreements_have_positive_uncertainty_and_missing_denominators():
    assert one_sided(0,36,.05,True)==pytest.approx(1-.05**(1/36))
    assert disagreement_bound([("u","u")]*36)["absolute_risk_difference_upper"]>0
    policy={"a":{"action":None,"harm":1},"b":{"action":None,"harm":0}}
    output=quantify(policy,policy,{"a":0,"b":0},10)
    assert output["delta"] is None and output["percentiles"] is None and output["undefined"]==10


def test_shortest_certificate_matches_exhaustive_subset_search():
    worlds=[("h",i) for i in (1,0,2)]
    actions=["default","a","b"]
    start=[(w,"default") for w in worlds]+[(worlds[0],a) for a in actions[1:]]
    rng=Random(263101)
    for _ in range(75):
        all_cells={(w,a):dict(J=rng.randrange(15),g=[rng.randrange(-4,3)]) for w in worlds for a in actions}
        rest=[k for k in all_cells if k not in start]
        costs=[len(start)+len(extra) for n in range(len(rest)+1) for extra in itertools.combinations(rest,n)
               if certificate(worlds,actions,{k:all_cells[k] for k in [*start,*extra]})[0]!="undecided"]
        got=shortest_witness(worlds,actions,lambda w,a:all_cells[w,a])
        assert got["cells"]==min(costs)
