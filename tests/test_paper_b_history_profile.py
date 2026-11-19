import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from run_paper_b_service_allocation import validate


def test_profile_replaces_scalar_and_stays_within_initial_population():
    cfg = json.loads((ROOT / "config/paper_b_scene_bank_l1.json").read_text())
    validate(cfg)
    size = cfg["cutoff_s"] - 1
    profile = dict(cfg, history_requests_per_side_s=0, history_rates_per_side=[0, 4] * (size // 2))
    validate(profile)
    for updates in (
        {"history_requests_per_side_s": 2},
        {"history_rates_per_side": [1] * (size - 1)},
        {"history_rates_per_side": [True] * size},
        {"history_rates_per_side": [1000] * size},
    ):
        with pytest.raises(ValueError):
            validate(dict(profile, **updates))
