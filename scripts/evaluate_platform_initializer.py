"""Read reference truth only after estimation; development diagnostics only."""
import json,csv,hashlib,math,collections,os
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from platform_geometry import Geometry
root=Path(__file__).resolve().parents[1];out=Path(os.environ.get('BUND_INIT_OUT',str(root/'artifacts/platform_initializer')))
state=json.loads((out/'estimated_state.json').read_text());t0=state['issue_time_s'];geom=Geometry()
cam=next(c for c in json.loads((root/'config/camera_calibration_4k.json').read_text(encoding='utf8'))['cameras'] if c['camera_id']=='02_platform34')
R=np.array(cam['world_mm_to_opencv_R']);translation=np.array(cam['world_mm_to_opencv_t_m']);K=np.array(cam['K_pixels']);w,h=cam['image_size']
truth=[]
with Path(os.environ.get('BUND_TRUTH_CSV',str(root/'artifacts/bund_reference/trajectories.csv'))).open(newline='') as stream:
    for row in csv.DictReader(stream):
        t=float(row['time_s'])
        if t>t0+1e-5:break
        if abs(t-t0)>1e-5 or row['floor'] not in geom.rows:continue
        p=np.array([float(row[k]) for k in ['x_m','y_m','z_m']]);q=R@(p+[0,1.515,0])+translation;pixel=K@q
        if q[2]>0 and 0<pixel[0]/pixel[2]<w and 0<pixel[1]/pixel[2]<h:
            truth.append(dict(id=int(row['agent_id']),position=p.tolist(),velocity=[float(row[k]) for k in ['vx_mps','vy_mps','vz_mps']],surface=row['floor']))
estimated=state['agents'];P=np.array([a['position_mean_m'] for a in estimated]);T=np.array([a['position'] for a in truth]);cost=np.linalg.norm(P[:,None,:]-T[None,:,:],axis=2)
ii,jj=linear_sum_assignment(cost);matches=[]
for i,j in zip(ii,jj):
    if cost[i,j]>3:continue
    d=sorted(cost[i]);matches.append(dict(estimated_id=estimated[i]['estimated_id'],reference_id=truth[j]['id'],position_distance_m=float(cost[i,j]),velocity_error_mps=float(np.linalg.norm(np.array(estimated[i]['velocity_mean_mps'])-truth[j]['velocity'])),same_surface=estimated[i]['surface']==truth[j]['surface'],ambiguous_assignment=bool(len(d)>1 and d[1]-d[0]<.5)))
report=dict(evidence='development diagnostics; not independent validation',source_state_sha256=hashlib.sha256((out/'estimated_state.json').read_bytes()).hexdigest(),protocol_sha256=hashlib.sha256((root/'config/platform_initializer.json').read_bytes()).hexdigest(),t0=t0,estimated_agents=len(estimated),reference_agents_in_geometric_frustum=len(truth),visibility_occlusion_not_evaluated=True,association='Hungarian one-to-one 3D distance, max 3 metres; associations are not identity ground truth',matches=matches,matched=len(matches),unmatched_estimates=len(estimated)-len(matches),ambiguous_matches=sum(m['ambiguous_assignment'] for m in matches))
if matches:
    report.update(association_position_rmse_m=math.sqrt(np.mean([m['position_distance_m']**2 for m in matches])),association_velocity_rmse_mps=math.sqrt(np.mean([m['velocity_error_mps']**2 for m in matches])),association_surface_agreement=sum(m['same_surface'] for m in matches)/len(matches))
report['not_established']=['detection recall','IDF1','unconditional population error','goal posterior accuracy','independent forecast skill']
(out/'development_evaluation.json').write_text(json.dumps(report,indent=2))
fig,ax=plt.subplots(figsize=(8,8))
for name,poly in geom.polygons.items():
    parts=list(poly.geoms) if hasattr(poly,'geoms') else [poly]
    for part in parts:
        x,z=part.exterior.xy;ax.plot(x,z,color='.7',linewidth=.6)
ax.scatter(T[:,0],T[:,2],s=30,facecolors='none',edgecolors='gray',label='Reference in frustum (occlusion unknown)')
ax.scatter(P[:,0],P[:,2],s=22,c='tab:blue',label='Estimated initial state')
V=np.array([a['velocity_mean_mps'] for a in estimated]);ax.quiver(P[:,0],P[:,2],V[:,0],V[:,2],color='tab:blue',angles='xy',scale_units='xy',scale=1)
ax.set(xlim=(48,100),ylim=(-200,-110),xlabel='MassMotion X (m)',ylabel='MassMotion Z (m)',title='Platform initialization at t=89.8 s; velocity arrows (m/s)');ax.set_aspect('equal');ax.legend(fontsize=7);fig.tight_layout();fig.savefig(out/'initialization_diagnostic.png',dpi=170);plt.close(fig)
print(json.dumps({k:v for k,v in report.items() if k!='matches'},indent=2))
