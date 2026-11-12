import json
from pathlib import Path
from baidu_body_client import BaiduBodyClient
root=Path(__file__).resolve().parents[1];out=root/'artifacts/platform_hybrid';out.mkdir(exist_ok=True)
source=root/'artifacts/baidu_tracking/20261111_131039/02_platform34/frames/0100.jpg'
client=BaiduBodyClient(root)
try:
    result=client.count(source,'1,1,1919,1,1919,2159,1,2159;1919,1,3839,1,3839,2159,1919,2159')
    result.update(source_frame=str(source),simulation_time_s=89.8,probe_only=True,expected_roi_count=2)
    result['roi_valid']=result['success'] and len(result.get('response',{}).get('area_counts',[]))==2
    (out/'static_api_probe.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
finally:client.close()
