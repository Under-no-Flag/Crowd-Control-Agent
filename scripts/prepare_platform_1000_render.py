import csv,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];base=root/'artifacts/platform_1000';out=base/'blender';out.mkdir(exist_ok=True)
cfg=json.loads((base/'reference_design.json').read_text());tracks={}
with (base/'trajectories.csv').open(newline='') as f:
    for r in csv.DictReader(f):
        t=float(r['time_s'])
        if t<69.6:continue
        if t>90.2:break
        tracks.setdefault(r['agent_id'],[]).append([t]+[float(r[k]) for k in ['x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps']]+[r['floor']])
payload=dict(cameras=[cfg['camera']],tracks=tracks,source_csv=str(base/'trajectories.csv'),coordinate_transform='Blender (X,Y,Z)=(MassMotion x,-z,y)',fps=5,resolution=[3840,2160])
(out/'tracks.json').write_text(json.dumps(payload,separators=(',',':')));print('DENSE_RENDER_TRACKS',len(tracks))
