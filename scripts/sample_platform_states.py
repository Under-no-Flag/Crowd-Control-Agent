"""Sample uncertainty without reading reference trajectories or true goals."""
import json,os
from pathlib import Path
import numpy as np
from platform_geometry import Geometry
root=Path(__file__).resolve().parents[1];out=Path(os.environ.get('BUND_INIT_OUT',str(root/'artifacts/platform_initializer')))
s=json.loads((out/'estimated_state.json').read_text());cfg=s['protocol'];g=Geometry();rng=np.random.default_rng(cfg['seed']);samples=[]
for index in range(cfg['ensemble_count']):
    agents=[]
    for a in s['agents']:
        p=np.array(a['position_mean_m']);v=np.array(a['velocity_mean_mps'])
        if index:
            for _ in range(30):
                q=rng.multivariate_normal(p,np.array(a['position_covariance'])+np.eye(3)*1e-8);hit=g.on_surface(a['surface'],q[0],q[2])
                if hit is not None:p=hit[0];break
            vv=rng.multivariate_normal(v,np.array(a['velocity_covariance'])+np.eye(3)*1e-8)
            if np.linalg.norm(vv)<=cfg['maximum_initial_speed_mps']:v=vv
        keys=list(a['next_region_posterior']);goal=str(rng.choice(keys,p=list(a['next_region_posterior'].values())))
        agents.append(dict(estimated_id=a['estimated_id'],position_m=p.tolist(),velocity_mps=v.tolist(),surface=a['surface'],goal=None if goal=='unknown_or_wait' else goal))
    samples.append(dict(sample=index,agents=agents))
(out/'state_ensemble.json').write_text(json.dumps(dict(note='Sample 0 uses mean positions/velocities; samples 1..19 sample spatial and velocity uncertainty, constrained to selected walkable surface. Goals sampled from registered heuristic posterior.',samples=samples),indent=2))
print('UNCERTAINTY_SAMPLES',len(samples))
