import json,math,statistics,random
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
old=json.loads((root/'config/bund_reference.json').read_text())['cameras']
new=json.loads((root/'config/closeup_cameras.json').read_text())['cameras']
data=json.loads((root/'artifacts/bund_reference/blender/tracks.json').read_text())
models=json.loads((root/'artifacts/people_scale_audit/scale_report.json').read_text(encoding='utf8'))['models']
def axes(c):
    eye=np.array(c['eye'],float);forward=np.array(c['target'])-eye;forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,1,0]);right/=np.linalg.norm(right);up=np.cross(right,forward)
    return eye,forward,right,up
def project(p,c,w,h):
    eye,forward,right,up=axes(c);r=np.array(p)-eye;d=np.dot(r,forward);f=h/2/math.tan(math.radians(15))
    return [w/2+f*np.dot(r,right)/d,h/2-f*np.dot(r,up)/d,d]
rows=[]
for a,b in zip(old,new):
    pairs=[]
    for aid,tr in data['tracks'].items():
        r=next((r for r in tr if abs(r[0]-b['start'])<1e-6),None)
        if not r:continue
        rng=random.Random(20261110+int(aid));rng.choice(models);scale=rng.uniform(.95,1.05)
        foot=r[1:4];head=[foot[0],foot[1]+1.72*scale,foot[2]]
        nf=project(foot,b,3840,2160);nh=project(head,b,3840,2160)
        if nf[2]<=0 or not(0<nf[0]<3840 and 0<nh[0]<3840 and 0<nf[1]<2160 and 0<nh[1]<2160):continue
        of=project(foot,a,1280,720);oh=project(head,a,1280,720)
        pairs.append(dict(agent_id=aid,old_height_px=abs(of[1]-oh[1]),new_height_px=abs(nf[1]-nh[1])))
    rows.append(dict(camera=b['name'],paired_agents=len(pairs),old_median_height_px=statistics.median(p['old_height_px'] for p in pairs),new_median_height_px=statistics.median(p['new_height_px'] for p in pairs),pairs=pairs))
report=dict(note='Geometric projected head-to-foot heights for the same agents fully within the new frustum at clip start. Occlusion is not evaluated; these are not detection labels.',cameras=rows)
(root/'artifacts/people_scale_audit/pixel_size_comparison.json').write_text(json.dumps(report,indent=2))
print([(r['camera'],r['paired_agents'],round(r['old_median_height_px'],1),round(r['new_median_height_px'],1)) for r in rows])
