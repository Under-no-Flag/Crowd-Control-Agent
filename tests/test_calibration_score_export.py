import json
from unittest.mock import patch

import pytest

from crowd_control_agent.evaluation.calibration_score_export import export, first_objects


def test_prefix_reader_stops_before_later_history(tmp_path):
    path = tmp_path / "prefix.json"
    path.write_text('{\n  "histories": [\n    {"id": "c01"},\n'
                    '    {"id": "c02"},\nTHIS MUST NEVER BE PARSED', encoding="utf8")
    rows, _ = first_objects(path, "histories", 2)
    assert [row["id"] for row in rows] == ["c01", "c02"]


@pytest.mark.parametrize("change", ["split", "identity"])
def test_rejects_wrong_scope_before_score_loader(tmp_path, change):
    folder = tmp_path / "artifacts/itaewon_gate4_intake_20261205/paper_b_itaewon_gate4_intake"
    folder.mkdir(parents=True)
    rows = [{"id": f"ref-itaewon-c0{i}", "split": "calibration"} for i in (1, 2)]
    rows[1]["split" if change == "split" else "id"] = "unauthorized"
    (folder / "release.json").write_text(json.dumps({"reference_histories": rows}, indent=2), encoding="utf8")
    with patch("crowd_control_agent.evaluation.calibration_score_export.authorized_loader") as loader:
        with pytest.raises(ValueError, match="authorized calibration"):
            export(tmp_path)
        loader.assert_not_called()
