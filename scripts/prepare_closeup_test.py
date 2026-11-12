import json
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'artifacts/bund_reference/blender_closeup_4k';out.mkdir(exist_ok=True)
data=json.loads((root/'artifacts/bund_reference/blender/tracks.json').read_text())
eyes=[[75,17,-61],[95,19,-160],[69,18,60]]
targets=[[52,1.7,-79],[72,3.5,-145],[46,1.7,43]]
for c,eye,target in zip(data['cameras'],eyes,targets):c.update(eye=eye,target=target)
data.update(fps=5,resolution=[3840,2160],purpose='Native 4K close-up frames at the same 5Hz and time interval as baseline API test; no upscaling or person-scale changes')
(out/'tracks.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
(root/'config/closeup_cameras.json').write_text(json.dumps({k:data[k] for k in ['cameras','fps','resolution','purpose']},indent=2),encoding='utf8')
audit=json.loads((root/'artifacts/people_scale_audit/scale_report.json').read_text(encoding='utf8'))
assert audit['proportion_pass']
print('Adult height range (m)',audit['rendered_height_min_m'],audit['rendered_height_max_m'],'mean',audit['rendered_height_mean_m'],'foot local Z max error',audit['foot_local_z_max_abs'])
