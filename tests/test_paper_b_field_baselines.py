import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from experiment_paper_b_camera_cadence import field_schedule
from experiment_paper_b_field_holdout import collapse, forecast


def test_camera_schedule_excludes_late_and_preserves_missing(tmp_path):
    day="2026-05-05"
    folder=tmp_path/day/"public"
    folder.mkdir(parents=True)
    issue=datetime.fromisoformat(day+"T17:00:00+08:00")
    (folder/"contract.json").write_text(json.dumps({"issue_time":issue.isoformat()}))
    with (folder/"observations.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["series","record_reference_time","available_at_proxy"])
        for series,t,a in [("cam",-61,-61),("cam",-20,-11),("cam",-20,-15),("cam",-5,1),("other",0,0)]:
            w.writerow([series,issue+timedelta(seconds=t),issue+timedelta(seconds=a)])
    assert field_schedule(tmp_path,day,"cam",60)==[(-20,-15)]


def test_revision_and_missing_trend_blocks():
    issue=datetime.fromisoformat("2026-05-05T17:00:00+08:00")
    t=issue-timedelta(minutes=10)
    obs=collapse([(t,t,4),(t,t,8),(t,t+timedelta(minutes=2),90)])
    assert obs==[(t,t,6)]
    assert forecast(obs,issue,15,20)=={"persistence":6,"two_block_trend":None}
    assert forecast([],issue,15,20)=={"persistence":None,"two_block_trend":None}
