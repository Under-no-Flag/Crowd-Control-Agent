"""Validate the public observation surface without opening hidden state files."""
import argparse
import json
import math
from pathlib import Path

def verify(path):
    bundle=json.loads(path.read_text(encoding='utf8'));allowed={'camera_id','track_id','observed_at','available_at','position_m','velocity_mps'}
    cameras=set(bundle['camera_ids']);assert len(cameras)==23,'Missing cameras'
    tracks={};counts={c:0 for c in cameras}
    for row in bundle['records']:
        assert set(row)==allowed,'Leaked or missing observation fields'
        assert row['camera_id'] in cameras
        assert bundle['state_time']-bundle['history_s']<=row['observed_at']<=bundle['state_time']
        assert row['observed_at']<=row['available_at']<=bundle['issue_time']
        assert len(row['position_m'])==3 and all(math.isfinite(x) for x in row['position_m'])
        key=row['camera_id'],row['track_id'];old=tracks.get(key)
        if row['velocity_mps'] is not None:
            assert len(row['velocity_mps'])==3 and all(math.isfinite(x) for x in row['velocity_mps'])
            if old:
                dt=row['observed_at']-old['observed_at'];assert dt==1
                assert max(abs((b-a)/dt-v) for a,b,v in zip(old['position_m'],row['position_m'],row['velocity_mps']))<1e-9
        if old:assert row['observed_at']>old['observed_at'],'Duplicate or unsorted track'
        tracks[key]=row;counts[row['camera_id']]+=1
    return dict(path=str(path),passed=True,records=len(bundle['records']),cameras=23,camera_counts=counts,
                input_scope='Public ObservationBundle only; hidden states not read')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('paths',nargs='+',type=Path);args=p.parse_args()
    for path in args.paths:
        result=verify(path);path.with_name('observation_contract_check.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result))
