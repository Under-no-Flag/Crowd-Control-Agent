import csv
import sqlite3

import pytest

from crowd_control_agent.experiments.bund_common import frame_prefix, packet
from crowd_control_agent.analysis.bund_ramp_motion import terminal


def test_review_uses_only_published_counts_and_includes_threshold(tmp_path):
    path=tmp_path/"archive_counts.csv"
    with path.open("w",newline="") as fh:
        w=csv.writer(fh)
        w.writerow(["second","lower_landing"])
        w.writerows((t,20 if t in range(200,209,2) else 800) for t in range(195,220))
    policy=dict(name="lower_landing",period_s=2,lag_s=2,samples=5,mean_minimum=20)
    result=packet(tmp_path,210,policy)
    assert result==dict(observed_s=[200,202,204,206,208],available_s=[202,204,206,208,210],
                        counts=[20]*5,high=True)
    assert not packet(tmp_path,210,{**policy,"mean_minimum":21})["high"]


def test_native_prefix_excludes_review_step_and_rejects_missing_frame(tmp_path):
    with sqlite3.connect(tmp_path/"waterfront.mmdb") as db:
        db.execute("create table Frames(FrameNumber integer primary key,FrameBlob blob)")
        db.executemany("insert into Frames values(?,?)",[(0,b"a"),(1,b"b"),(2,b"c")])
    prefix=frame_prefix(tmp_path,2)
    with sqlite3.connect(tmp_path/"waterfront.mmdb") as db:
        db.execute("update Frames set FrameBlob=? where FrameNumber=2",(b"d",))
    assert frame_prefix(tmp_path,2)==prefix
    with sqlite3.connect(tmp_path/"waterfront.mmdb") as db:
        db.execute("delete from Frames where FrameNumber=1")
    with pytest.raises(ValueError):
        frame_prefix(tmp_path,2)


def test_terminal_ramp_counts_include_connecting_landings_and_exclude_exits(tmp_path):
    (tmp_path/"events.csv").write_text("second,id,event\n1,10,birth\n1,11,birth\n1,12,birth\n4,12,exit\n")
    (tmp_path/"archive_states.json").write_text(
        '{"floors":[[10,0,"BC_Ramp07_2"],[11,0,"BC_Ramp07Mid1"],[12,0,"BC_Ramp07_2"],[10,4,"MainPlatform"]]}')
    ids,counts=terminal(tmp_path,4)
    assert set(ids)=={10,11}
    assert counts==dict(incomplete=2,mid=1,ramp=2)
