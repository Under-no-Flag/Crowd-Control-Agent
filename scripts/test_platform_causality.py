"""A malformed future observation must not affect a cutoff initialization."""
import json,subprocess,sys,os
from pathlib import Path
root=Path(__file__).resolve().parents[1];base=Path(os.environ.get('BUND_INIT_OUT',str(root/'artifacts/platform_initializer')))
s=json.loads((base/'estimated_state.json').read_text());out=base/'causality_check';out.mkdir(exist_ok=True)
source=Path(s['provenance']['api_response_file']);fake=out/'responses_with_future.jsonl'
records=source.read_text(encoding='utf8').rstrip()+'\n'+json.dumps(dict(simulation_time_s=s['issue_time_s']+.2,response=dict(person_info=[dict(ID='future_poison',location={})])))+'\n'
fake.write_text(records,encoding='utf8')
subprocess.run([sys.executable,str(root/'scripts/estimate_platform_state.py'),'--responses',str(fake),'--output-dir',str(out/'state')],check=True)
other=json.loads((out/'state/estimated_state.json').read_text())
assert other['agents']==s['agents'],'Future observation affected estimated state'
(out/'verification.json').write_text(json.dumps(dict(success=True,agents_unchanged=len(s['agents']),test='Malformed observation after t0 is ignored before detector fields are accessed'),indent=2))
print('CAUSAL_CUTOFF_TEST_PASSED',len(s['agents']))
