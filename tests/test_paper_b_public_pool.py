import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_paper_b_residual_validation import public_pool


def test_only_timely_public_observations_can_define_the_world_pool():
    spec = {"issue_s":10,"public_features":[2,5],"worlds":{"x":{"rates":[3,1]},"y":{"rates":[1,3]}}}
    packet = {"available_at":10,"issue":10,"total":4,"features":[2,5],"booked":[2,1]}
    assert public_pool(packet,spec,[1,1])[0] == ["x"]
    with pytest.raises(ValueError,match="information set"):
        public_pool(dict(packet,available_at=11),spec,[1,1])
    assert public_pool(dict(packet,features=[2,200]),spec,[1,1])[0] == []
