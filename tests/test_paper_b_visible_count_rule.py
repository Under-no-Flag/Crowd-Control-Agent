import csv
import gzip
import hashlib
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from experiment_paper_b_visible_count_rule import action,public_counts,threshold


def archive(path, rows):
    h = hashlib.sha256()
    with gzip.open(path,"wt",newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["available_second","track","x_m","z_m"])
        for row in rows:
            writer.writerow(row)
            h.update(struct.pack("<iIdd",*row))
    return h.hexdigest()


def test_registered_percentile_and_strict_trigger():
    t = threshold([4,1,2,3])
    reg = dict(threshold_people=t,trigger_action="a",otherwise="baseline")
    assert t==3 and action(3,reg)=="baseline" and action(4,reg)=="a"
    assert threshold([10])==10


def test_final_frame_counts_from_committed_public_stream(tmp_path):
    path = tmp_path/"public.gz"
    sig = archive(path,[(1,3,0.,0.),(2,3,1.,0.),(2,4,2.,0.)])
    assert public_counts(path,2,sig)==[1,2]
    with pytest.raises(ValueError):
        public_counts(path,1,sig)
    with pytest.raises(ValueError):
        public_counts(path,2,"0"*64)


def test_duplicate_track_fails_before_scoring(tmp_path):
    path = tmp_path/"public.gz"
    sig=archive(path,[(1,3,0.,0.),(1,3,0.,1.)])
    with pytest.raises(ValueError,match="Duplicate"):
        public_counts(path,1,sig)
