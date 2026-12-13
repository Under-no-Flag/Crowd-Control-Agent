import csv
import json
from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.csv_output import csv_rows
from crowd_control_agent.evaluation import site_summary


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "preset",
    ["paper_b_budget_reference_eight", "paper_b_budget_methods_six", "paper_b_five_sites"],
)
def test_retired_presets_cannot_dispatch_methods(preset, capsys):
    with pytest.raises(SystemExit) as exc:
        main(["plan", "--workspace", str(ROOT), "--preset", preset])
    assert exc.value.code == 2
    assert "legacy Paper B comparison is retired" in capsys.readouterr().err


def test_five_site_archive_report_remains_available(tmp_path, monkeypatch, capsys):
    def export(root, storage, spec, destination):
        assert root == ROOT
        assert storage == tmp_path / spec["id"]
        assert destination == ROOT / "doc/record/assets"
        assert len(spec["tasks"]) == 5
        return {"archive": spec["id"]}

    monkeypatch.setattr(site_summary, "export", export)
    main(["report", "--workspace", str(ROOT), "--preset", "paper_b_five_sites", "--out", str(tmp_path)])
    assert json.loads(capsys.readouterr().out) == {"archive": "paper_b_five_sites_20261125_v1"}


def test_shared_csv_keeps_missing_values_distinct_from_zero(tmp_path):
    path = tmp_path / "report.csv"
    csv_rows(path, [{"value": None, "label": "人群"}, {"value": 0, "label": "u0"}])
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        assert list(csv.DictReader(stream)) == [
            {"value": "NA", "label": "人群"}, {"value": "0", "label": "u0"},
        ]
