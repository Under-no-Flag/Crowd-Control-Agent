from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from compare_paper_b_clustered_endpoints import paired


def test_conditional_denominators_recomputed_after_cluster_sampling():
    a={"early":[3,1,.5,9],"late":[1,1,0,1]}
    b={"early":[3,3,1,3],"late":[1,0,0,0]}
    result=paired(a,b)
    assert result["left"]==dict(coverage=.5,risk=.25,all_loss=2.5)
    assert result["right"]["risk"]==1/3
    assert result["resamples"]==4 and result["undefined_resamples"]==1
    assert result["delta_risk"]==.25-1/3
