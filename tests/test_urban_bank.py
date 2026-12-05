from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments.urban_bank import validate_design
from crowd_control_agent.provenance import read, write


ROOT = Path(__file__).resolve().parents[1]
PRESET = "paper_b_itaewon_mode_b"


def test_urban_candidates_register_verified_and_separate(tmp_path, capsys):
    options = ["--workspace", str(ROOT), "--preset", PRESET, "--out", str(tmp_path)]
    main(["register", *options])
    folder = tmp_path / PRESET
    release = folder / "release.json"
    assert read(release)["status"] == "candidate_registration"
    assert "histories" not in read(folder / "protocol.json")
    assert len(read(folder / "calibration/recipes.json")["histories"]) == 10
    assert len(read(folder / "calibration/phase_grid.json")["points"]) == 195
    assert len(read(folder / "evaluation_inputs/validation_recipes.json")["histories"]) == 24
    assert len(read(folder / "evaluation_inputs/ood_recipes.json")["histories"]) == 12
    grid = folder / "evaluation_inputs/verification_grid.json"
    assert len(read(grid)["positions_and_times"]) == 256
    main(["verify", *options, "--reference", str(release)])
    assert '"formal_benchmark_allowed": false' in capsys.readouterr().out

    write(grid, {"positions_and_times": []})
    with pytest.raises(SystemExit, match="2"):
        main(["verify", *options, "--reference", str(release)])
    assert "Changed registered input" in capsys.readouterr().err


@pytest.mark.parametrize("defect", ["seed_overlap", "wrong_ood_topology"])
def test_urban_bank_rejects_invalid_heldout_recipes(defect):
    protocol = read(ROOT / f"config/experiments/protocols/{PRESET}.json")
    rows = read(ROOT / f"config/experiments/heldout/{PRESET}.json")["histories"]
    if defect == "seed_overlap":
        rows[0]["search_seeds"][0] = rows[-1]["evaluation_seeds"][0]
        message = "Random stream overlap"
    else:
        rows[-1]["demand"]["network_variant"] = "base_v3"
        message = "Incorrect network variant"
    with pytest.raises(ValueError, match=message):
        validate_design(protocol, rows)
