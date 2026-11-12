"""Causal head-box inverse projection + surface mixture + Kalman filtering.

Allowed data: Baidu responses, static map, camera and registered priors only.
Reference CSV, hidden_truth, and render model identity are never read here.
"""
import json,math,collections,hashlib,argparse,os
from pathlib import Path
import numpy as np
from platform_geometry import Geometry
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('BUND_INIT_OUT',str(ROOT/'artifacts/platform_initializer')));OUT.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser();parser.add_argument('--responses',type=Path);parser.add_argument('--output-dir',type=Path);args=parser.parse_args()
if args.output_dir:OUT=args.output_dir;OUT.mkdir(parents=True,exist_ok=True)
cfg=json.loads((ROOT/'config/platform_initializer.json').read_text());geom=Geometry()
cal=json.loads((ROOT/'config/camera_calibration_4k.json').read_text(encoding='utf8'))
cam=next(c for c in cal['cameras'] if c['camera_id']==cfg['camera_id'])
comparison=json.loads(Path(os.environ.get('BUND_API_COMPARISON',str(ROOT/'artifacts/closeup_baidu/comparison.json'))).read_text(encoding='utf8'))
case=next(c for c in comparison['tests'] if c['camera']==cfg['camera_id'])
path=args.responses or Path(case['report']).parent/cfg['camera_id']/'responses.jsonl';records=[json.loads(l) for l in path.read_text(encoding='utf8').splitlines()]
K=np.array(cam['K_pixels']);R=np.array(cam['world_mm_to_opencv_R']);origin=np.array(cam['position_world_mm_m']);invK=np.linalg.inv(K)
filters={};events=[];counts=collections.Counter();goals=geom.goals()
for record in records:
    now=record['simulation_time_s']
    if now>cfg['issue_time_s']+1e-6:break
    for det in record['response'].get('person_info',[]):
        if 'ID' not in det or 'location' not in det:continue
        key=f"{cfg['camera_id']}:{case['result']['case_id']}:{det['ID']}";box=det['location']
        uv=np.array([box['left']+box['width']/2,box['top']+box['height']/2,1.])
        ray=R.T@invK@uv;ray/=np.linalg.norm(ray);hyp=[]
        old=filters.get(key);prediction=None
        if old:
            dt=now-old['time'];F=np.eye(4);F[0,2]=F[1,3]=dt
            prediction=F@old['state'];P=F@old['cov']@F.T+np.diag([.03,.03,.2,.2])*max(dt,.2)
        for h in cfg['head_anchor_samples_m']:
            prior=math.exp(-.5*((h-cfg['head_anchor_mean_m'])/cfg['head_anchor_sd_m'])**2)
            for surface,p,tri in geom.candidates(origin,ray,h+cfg['render_root_lift_m']):
                weight=prior
                if prediction is not None:
                    delta=p[[0,2]]-prediction[:2];S=P[:2,:2]+np.eye(2)*.2
                    weight*=math.exp(-.5*min(float(delta@np.linalg.solve(S,delta)),100))
                    if surface!=old['surface']:weight*=.6
                hyp.append((surface,p,tri,weight))
        counts['head_boxes']+=1
        if not hyp or sum(h[3] for h in hyp)<1e-15:
            counts['unlocated_boxes']+=1;continue
        surfaceweights=collections.defaultdict(float)
        for s,p,tri,w in hyp:surfaceweights[s]+=w
        total=sum(surfaceweights.values());posterior={s:w/total for s,w in surfaceweights.items()}
        surface=max(posterior,key=posterior.get);selected=[h for h in hyp if h[0]==surface]
        weights=np.array([h[3] for h in selected]);weights/=weights.sum();points=np.array([h[1] for h in selected]);mean=weights@points
        hit=geom.on_surface(surface,mean[0],mean[2])
        if hit is None:
            s,mean,tri,w=max(selected,key=lambda h:h[3]);hit=(mean,tri)
        mean,tri=hit;xy=points[:,[0,2]];z=mean[[0,2]];D=xy-z
        noise=(D*weights[:,None]).T@D+np.eye(2)*.04
        if prediction is None:
            state=np.r_[z,[0.,0.]];cov=np.zeros((4,4));cov[:2,:2]=noise;cov[2:,2:]=np.eye(2)*2
            history=[]
        else:
            residual=z-prediction[:2];S=P[:2,:2]+noise;mahal=float(residual@np.linalg.solve(S,residual))
            if mahal>cfg['innovation_chi2_gate']:
                counts['rejected_innovations']+=1;continue
            gain=np.linalg.solve(S,P[:2,:]).T;state=prediction+gain@residual
            cov=(np.eye(4)-gain@np.eye(4)[:2])@P;cov=(cov+cov.T)/2;history=old['history']
        filters[key]=dict(state=state,cov=cov,surface=surface,surface_posterior=posterior,time=now,history=history+[now],triangle=tri,box=box)
        events.append(dict(time_s=now,estimated_id=key,position_measurement_m=mean.tolist(),surface=surface,head_pixel=uv[:2].tolist()))

agents=[];rejected=[]
for key,f in filters.items():
    age=cfg['issue_time_s']-f['time'];recent=sum(t>=cfg['issue_time_s']-cfg['recent_window_s']-1e-6 for t in f['history'])
    if age>cfg['maximum_staleness_s'] or recent<cfg['minimum_recent_observations']:
        rejected.append(dict(id=key,reason='stale_or_short',age_s=age,recent_observations=recent));continue
    state=f['state'].copy();state[:2]+=age*state[2:];speed=np.linalg.norm(state[2:])
    Fage=np.eye(4);Fage[0,2]=Fage[1,3]=age
    state_cov=Fage@f['cov']@Fage.T+np.diag([.03,.03,.2,.2])*age
    if speed>cfg['maximum_initial_speed_mps']:
        rejected.append(dict(id=key,reason='speed_gate',speed=float(speed)));continue
    hit=geom.on_surface(f['surface'],*state[:2])
    if hit is None:
        rejected.append(dict(id=key,reason='predicted_position_outside_surface'));continue
    p,tri=hit;n=geom.normals[tri];dy=np.array([-n[0]/n[1],-n[2]/n[1]]) if abs(n[1])>1e-8 else np.zeros(2)
    J=np.array([[1,0],list(dy),[0,1]]);v=J@state[2:]
    logits=[]
    for g in goals:
        target=np.array(g['position']);steer=target-p
        if g['surface']!=f['surface'] and f['surface'] in ['MainPlatform','Platform34Raised']:
            rows=[r for name,r in geom.rows.items() if name.startswith('Stair34_')]
            endpoint=0 if f['surface']=='MainPlatform' else 1
            centres=[np.mean(r['explicit_goal_lines'][endpoint],axis=0) for r in rows]
            steer=min(centres,key=lambda c:np.linalg.norm(c-p))-p
        alignment=float(v[[0,2]]@steer[[0,2]]/(max(np.linalg.norm(v[[0,2]]),.1)*max(np.linalg.norm(steer[[0,2]]),.1)))
        logits.append(2.5*alignment-.012*np.linalg.norm(target-p))
    probs=np.exp(np.array(logits)-max(logits));probs=probs/probs.sum()*.8
    goalpost={g['name']:float(q) for g,q in zip(goals,probs)};goalpost['unknown_or_wait']=.2
    agents.append(dict(estimated_id=key,position_mean_m=p.tolist(),position_covariance=(J@state_cov[:2,:2]@J.T).tolist(),velocity_mean_mps=v.tolist(),velocity_covariance=(J@state_cov[2:,2:]@J.T).tolist(),surface=f['surface'],surface_posterior=f['surface_posterior'],next_region_posterior=goalpost,final_destination_status='unknown',observation_time_s=f['time'],available_at_s=f['time'],staleness_s=age,recent_observations=recent,source_box=f['box']))
assert agents,'No confirmed local agents'
snapshot=dict(issue_time_s=cfg['issue_time_s'],scope='camera_02_local_platform',coverage_status='partial',unobserved_population=None,availability_model=cfg['availability_model'],availability_note='Offline zero-latency replay only, not online latency evidence',goals=goals,agents=agents,protocol=cfg,provenance=dict(api_response_file=str(path),api_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),reference_truth_read=False,calibration_file='config/camera_calibration_4k.json'))
(OUT/'estimated_state.json').write_text(json.dumps(snapshot,indent=2))
(OUT/'estimator_report.json').write_text(json.dumps(dict(success=True,counts=dict(counts),track_ids_seen=len(filters),initialized_agents=len(agents),excluded_tracks=rejected,all_states_on_walkable_surfaces=True,limitation='Anchor height prior uncalibrated; raw API IDs not stitched; next-goal probabilities heuristic, not validated'),indent=2))
(OUT/'observation_positions.json').write_text(json.dumps(events))
rng=np.random.default_rng(cfg['seed']);samples=[]
for index in range(cfg['ensemble_count']):
    sample=[]
    for a in agents:
        keys=list(a['next_region_posterior']);p=list(a['next_region_posterior'].values());goal=str(rng.choice(keys,p=p))
        sample.append(dict(estimated_id=a['estimated_id'],position_m=a['position_mean_m'],velocity_mps=a['velocity_mean_mps'],surface=a['surface'],goal=None if goal=='unknown_or_wait' else goal))
    samples.append(dict(sample=index,agents=sample))
(OUT/'goal_ensemble.json').write_text(json.dumps(dict(note='Goal-only ensemble; spatial covariance is recorded but not sampled in v1',samples=samples),indent=2))
print('PLATFORM_ESTIMATOR',len(agents),'agents',dict(counts),flush=True)
