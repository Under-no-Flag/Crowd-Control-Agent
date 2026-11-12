"""Count-conserving anonymous realizations; no reference identities/positions."""
import json,math,collections
from pathlib import Path
import numpy as np
from shapely.geometry import Point
from build_platform_hybrid_state import allocate
from hybrid_geometry import HybridGeometry,ROOT,hybrid_output

def sample(output=None):
    out=Path(output or hybrid_output());state=json.loads((out/'hybrid_initial_state.json').read_text());cfg=state['protocol'];h=HybridGeometry();support=json.loads((hybrid_output()/'region_support.json').read_text());rng=np.random.default_rng(cfg['seed']);samples=[];distance=cfg['minimum_body_distance_m'];safe={name:poly.buffer(-cfg['sampler_body_wall_clearance_m']) for name,poly in h.g.polygons.items()}
    for name in list(safe):
        if name in ['MainPlatform','Platform34Raised']:
            for stair,poly in h.g.polygons.items():
                if stair.startswith('Stair'):safe[name]=safe[name].difference(poly.buffer(cfg['sampling_floor_stair_clearance_m']))
    for index in range(cfg['ensemble_count']):
        rows=[];occupied=collections.defaultdict(list)
        def nearby(p):
            key=(math.floor(p[0]/distance),math.floor(p[2]/distance))
            return [q for dx in [-1,0,1] for dz in [-1,0,1] for q in occupied[(key[0]+dx,key[1]+dz)]]
        def add(row):
            p=row['position_m'];occupied[(math.floor(p[0]/distance),math.floor(p[2]/distance))].append(np.array(p));rows.append(row)
        def separated(p):return all(np.linalg.norm(np.array(p)-q)>=distance for q in nearby(p))
        for a in state['individuals']:
            p=np.array(a['position_mean_m']);v=np.array(a['velocity_mean_mps']);rid=a['ownership_region']
            if index:
                for _ in range(50):
                    q=rng.multivariate_normal(p,np.array(a['position_covariance'])+np.eye(3)*1e-9);hit=h.g.on_surface(a['surface'],q[0],q[2])
                    if hit is not None and h.owner(hit[0])==rid and h.visible(hit[0]) and separated(hit[0]):p=hit[0];break
            if not separated(p):raise RuntimeError('Observed individual overlap: '+a['estimated_id'])
            goal=str(rng.choice(list(a['next_region_posterior']),p=list(a['next_region_posterior'].values())));add(dict(estimated_id=a['estimated_id'],source_kind='observed_individual',ownership_region=rid,surface=a['surface'],position_m=p.tolist(),velocity_mps=v.tolist(),goal=None if goal=='unknown_or_wait' else goal))
        central=[g['count'] for g in state['groups']];factor=1 if index==0 else float(rng.uniform(1-cfg['count_scenario_fraction'],1+cfg['count_scenario_fraction']));Ns=allocate(round(sum(central)*factor),central) if central else []
        realized={};group_directions={}
        for group,N in zip(state['groups'],Ns):
            rid=group['ownership_region'];cells=support[rid]['cells'];weights=np.array([c['area_m2'] for c in cells]);weights/=weights.sum();cumulative=np.cumsum(weights);realized[group['id']]=N
            components=list(group['direction_mixture']);probs=np.array(list(group['direction_mixture'].values()))
            if index:probs=rng.dirichlet(np.maximum(probs*max(sum(group['direction_observed_tracks'].values()),3),.2))
            group_directions[group['id']]={c:float(p) for c,p in zip(components,probs)}
            for n in range(N):
                for trial in range(4000):
                    cell=cells[min(int(np.searchsorted(cumulative,rng.random())),len(cells)-1)];x,y,z=cell['centre'];q=[x+rng.uniform(-cell['half_width'],cell['half_width']),y,z+rng.uniform(-cell['half_width'],cell['half_width'])];hit=h.g.on_surface(cell['surface'],q[0],q[2])
                    if hit is None or not safe[cell['surface']].covers(Point(q[0],q[2])):continue
                    p,tri=hit
                    if cell['surface'].startswith('Stair'):
                        row=h.g.rows[cell['surface']]
                        if min(abs(p[1]-row['low_m']),abs(p[1]-row['high_m']))<cfg['sampling_stair_end_height_margin_m']:continue
                    if h.owner(p)!=rid or not h.visible(p) or not separated(p):continue
                    break
                else:raise RuntimeError(f'Count/geometry incompatibility: {rid}, wanted {N}, packed {n}; no silent deletion')
                label=str(rng.choice(components,p=probs));speed=0 if label=='stationary' else float(np.clip(rng.normal(group['speed_mean_mps'][label],.15),.05,2.))
                vx,vz={'north':(0,speed),'south':(0,-speed),'east':(speed,0),'west':(-speed,0),'stationary':(0,0)}[label];normal=h.g.normals[tri];vy=-(normal[0]*vx+normal[2]*vz)/normal[1] if abs(normal[1])>1e-8 else 0
                level='Raised' if cell['surface']=='Platform34Raised' or (cell['surface'].startswith('Stair') and p[1]>3.5) else 'Main'
                if label=='east':level='Main'
                if label=='west':level='Raised'
                goal=None if label=='stationary' else 'Init_'+level+('North' if label=='north' or (label in ['east','west'] and rng.random()<.5) else 'South')
                add(dict(estimated_id=f'anonymous:{index}:{rid}:{n}',source_kind='anonymous_group_sample',group_id=group['id'],ownership_region=rid,surface=cell['surface'],position_m=p.tolist(),velocity_mps=[vx,float(vy),vz],direction_component=label,goal=goal))
        samples.append(dict(sample=index,count_sensitivity_factor=factor,group_counts=realized,group_direction_mixtures=group_directions,agents=rows));print('HYBRID_SAMPLE',index,len(rows),flush=True)
    (out/'state_ensemble.json').write_text(json.dumps(dict(note='Anonymous positions and uncalibrated count/direction sensitivity realizations, not recovered identities or calibrated prediction intervals. Anonymous placement excludes shared landing centres and floor/stair overlap buffers; regional counts stay fixed.',samples=samples),indent=2))
    # Adapter contract for the tested SDK; authoritative group state stays above.
    agents=[dict(estimated_id=a['estimated_id'],position_mean_m=a['position_m'],velocity_mean_mps=a['velocity_mps'],surface=a['surface'],source_kind=a['source_kind'],ownership_region=a['ownership_region']) for a in samples[0]['agents']]
    (out/'estimated_state.json').write_text(json.dumps(dict(issue_time_s=state['state_time_s'],availability_model=cfg['availability_model'],scope='camera_02_hybrid_observed_support',coverage_status='partial',unobserved_population=None,agents=agents,goals=state['goals'],protocol=cfg,provenance=dict(reference_truth_read=False,authoritative_state='hybrid_initial_state.json',anonymous_positions_are_samples=True)),indent=2));return samples
if __name__=='__main__':sample()
