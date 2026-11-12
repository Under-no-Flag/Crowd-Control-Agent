"""Poison future count and tracking observations; estimated hybrid state must match."""
import json,hashlib
from pathlib import Path
from build_platform_hybrid_state import build,ROOT
from hybrid_geometry import hybrid_output
base=hybrid_output();out=base/'causality_check';out.mkdir(exist_ok=True)
s=json.loads((base/'hybrid_initial_state.json').read_text());t=s['state_time_s']
count=out/'counts_with_future.jsonl';dynamic=out/'tracking_with_future.jsonl';coarse=out/'coarse_counts_with_future.jsonl'
poison='\n'+json.dumps(dict(observed_at_s=t+.2,available_at_s=t+.2,response=None))+'\n'+json.dumps(dict(observed_at_s=t,available_at_s=t+.2,response=None))+'\n'
count.write_text((base/'count_responses.jsonl').read_text().rstrip()+poison)
if (base/'coarse_count_responses.jsonl').exists():coarse.write_text((base/'coarse_count_responses.jsonl').read_text().rstrip()+poison)
dynamic.write_text((ROOT/'artifacts/baidu_tracking/20261111_131039/02_platform34/responses.jsonl').read_text(encoding='utf8').rstrip()+'\n'+json.dumps(dict(simulation_time_s=t+.2,response=None))+'\n')
other=build(out/'state',count,dynamic,coarse)
if 'spatial_initialization' in s:
    from sample_dmcount_density import latest_density_record
    records=list(map(json.loads,(base/'count_responses.jsonl').read_text().splitlines()))
    latest=latest_density_record(records,t)
    poisoned=records+[dict(observed_at_s=t+.2,available_at_s=t+.2,success=True,density_file=None),dict(observed_at_s=t,available_at_s=t+.2,success=True,density_file=None)]
    assert latest_density_record(poisoned,t)==latest
    assert latest['density_sha256']==s['spatial_initialization']['density_sha256']
    assert hashlib.sha256(Path(latest['density_file']).read_bytes()).hexdigest()==latest['density_sha256']
    # Count/motion construction is identical; the explicit spatial-stage label differs.
    for old,new in zip(other['groups'],s['groups']):
        assert new['position_detail_source'].startswith('DM-Count image-mass-conditioned camera rays')
        old['position_detail_source']=new['position_detail_source']
for field in ['regions','individuals','groups','unknown_regions','consistency_checks']:assert other[field]==s[field],field
report=dict(success=True,future_count_and_tracking_ignored=True,not_yet_available_past_counts_ignored=True,hybrid_state_sha256=hashlib.sha256((base/'hybrid_initial_state.json').read_bytes()).hexdigest())
(out/'verification.json').write_text(json.dumps(report,indent=2));print('HYBRID_CAUSALITY_PASSED')
