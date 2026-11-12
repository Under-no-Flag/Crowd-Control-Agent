"""Extract only the reference-video interval, retaining native coordinates."""
import csv,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];source=root/'artifacts/bund_reference'
out=source/'blender';out.mkdir(exist_ok=True)
cfg=json.loads((root/'config/bund_reference.json').read_text())
lo=min(c['start'] for c in cfg['cameras'])-.4
hi=max(c['start']+c['duration'] for c in cfg['cameras'])+.4
tracks={}
with (source/'trajectories.csv').open(newline='') as stream:
    for r in csv.DictReader(stream):
        t=float(r['time_s'])
        if t<lo:continue
        if t>hi:break
        aid=r['agent_id']
        tracks.setdefault(aid,[]).append([t]+[float(r[k]) for k in ['x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps']]+[r['floor']])
payload=dict(cameras=cfg['cameras'],tracks=tracks,source_csv=str(source/'trajectories.csv'),coordinate_transform='Blender (X,Y,Z)=(MassMotion x,-z,y)',fps=25,resolution=[1280,720])
(out/'tracks.json').write_text(json.dumps(payload,separators=(',',':')),encoding='utf8')
print('Tracks prepared:',len(tracks),'rows',sum(map(len,tracks.values())))
