import json,sqlite3,math,hashlib,xml.etree.ElementTree as ET,os
from pathlib import Path
import numpy as np
from platform_geometry import Geometry
root=Path(__file__).resolve().parents[1];out=Path(os.environ.get('BUND_INIT_OUT',str(root/'artifacts/platform_initializer')));s=json.loads((out/'estimated_state.json').read_text());g=Geometry()
cam=next(c for c in json.loads((root/'config/camera_calibration_4k.json').read_text(encoding='utf8'))['cameras'] if c['camera_id']=='02_platform34')
K=np.array(cam['K_pixels']);R=np.array(cam['world_mm_to_opencv_R']);t=np.array(cam['world_mm_to_opencv_t_m']);origin=np.array(cam['position_world_mm_m']);roundtrip=[];exact_roundtrip=[]
for name,row in g.rows.items():
    triangles=g.tri[g.names==name];centres=triangles.mean(axis=1);p=centres[np.argmin(np.linalg.norm(centres-np.array(cam['look_at_world_mm_m']),axis=1))]
    q=K@(R@(p+[0,1.515,0])+t);uv=q/q[2];ray=R.T@np.linalg.inv(K)@uv;ray/=np.linalg.norm(ray)
    # Blender exports single-precision R/t. R.T and the recorded eye differ
    # from the exact algebraic inverse by ~20 micrometres on this scene.
    hits=g.candidates(origin,ray,1.515);err=min(np.linalg.norm(x-p) for surface,x,tri in hits if surface==name);assert err<1e-4,(name,err);roundtrip.append(float(err))
    inverse_R=np.linalg.inv(R);exact_ray=inverse_R@np.linalg.inv(K)@uv;exact_ray/=np.linalg.norm(exact_ray)
    hits=g.candidates(-inverse_R@t,exact_ray,1.515);err=min(np.linalg.norm(x-p) for surface,x,tri in hits if surface==name);assert err<1e-8,(name,err);exact_roundtrip.append(float(err))
for a in s['agents']:
    assert a['observation_time_s']<=s['issue_time_s']+1e-6 and a['available_at_s']<=s['issue_time_s']+1e-6
    assert g.on_surface(a['surface'],a['position_mean_m'][0],a['position_mean_m'][2]) is not None
    for field in ['position_covariance','velocity_covariance']:
        cov=np.array(a[field]);assert np.min(np.linalg.eigvalsh(cov))>=-1e-7
    assert abs(sum(a['next_region_posterior'].values())-1)<1e-6
    assert abs(sum(a['surface_posterior'].values())-1)<1e-6
r=json.loads((out/'injection_report.json').read_text());assert r['success'],r.get('error')
for run in ['InjectionSmoke','PlatformEstimated']:
    with sqlite3.connect(str(out/(run+'.mmdb'))) as db:assert db.execute('PRAGMA quick_check').fetchone()[0]=='ok'
samples=json.loads((out/'state_ensemble.json').read_text());assert len(samples['samples'])==20
injected={c['estimated_id']:c for c in r['estimated']['checks']}
for a in samples['samples'][0]['agents']:
    c=injected[a['estimated_id']]
    assert np.allclose(a['position_m'],c['geometry_projection']['input_position'],rtol=0,atol=1e-10)
    assert np.linalg.norm(np.array(a['velocity_mps'])-c['velocity'])<.002
    assert c['expected_surface']==c['actual_surface']
    if a['surface']!=c['expected_surface']:
        assert a['surface'].startswith('Stair34_') and c['expected_surface']=='Platform34Raised'
        hit=g.on_surface(c['expected_surface'],a['position_m'][0],a['position_m'][2]);assert hit is not None
        assert abs(hit[0][1]-a['position_m'][1])<1e-5
        assert c['geometry_projection']['input_surface']==a['surface']
for a,b in zip(s['agents'],samples['samples'][0]['agents']):
    assert a['estimated_id']==b['estimated_id']
    assert a['position_mean_m']==b['position_m'] and a['velocity_mean_mps']==b['velocity_mps']
for sample in samples['samples']:
    assert len(sample['agents'])==len(s['agents'])
    for a in sample['agents']:assert g.on_surface(a['surface'],a['position_m'][0],a['position_m'][2]) is not None
frames=json.loads((out/'initialized_prediction.json').read_text());assert len(frames)==150
assert abs(frames[0]['global_time_s']-90)<1e-6 and abs(frames[-1]['global_time_s']-119.8)<1e-6
previous={c['native_id']:c['position'] for c in r['estimated']['checks']};steps=[]
for frame in frames:
    current={}
    for a in frame['agents']:
        assert np.isfinite(a['position']+a['velocity']).all()
        if a['id'] in previous:steps.append(float(np.linalg.norm(np.array(a['position'])-previous[a['id']])))
        current[a['id']]=a['position']
    previous=current
assert max(steps)<1, 'More than 1 metre displacement in one 0.2s step'
source=ET.parse('E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm').getroot().find('Objects')
replay=ET.parse(out/'platform_initialized_replay.mm').getroot().find('Objects')
def canonical_element(e):return (e.tag,tuple(sorted(e.attrib.items())),(e.text or '').strip(),tuple(canonical_element(c) for c in e))
for obj in source:assert canonical_element(obj)==canonical_element(replay.find(obj.tag)),obj.tag
report=dict(success=True,initialized_agents=len(s['agents']),ray_roundtrip_surfaces=len(roundtrip),ray_roundtrip_max_error_m=max(roundtrip),exact_inverse_roundtrip_max_error_m=max(exact_roundtrip),ray_roundtrip_tolerance_note='Operational transpose/eye uses 0.1mm tolerance for float32 Blender export; algebraic inverse separately checked at 1e-8m',covariance_and_probability_checks_passed=True,sqlite_quick_check='ok',original_scene_objects_preserved=True,snapshot_matches_injected_state=True,forecast_frames=len(frames),forecast_first_agents=len(frames[0]['agents']),forecast_last_agents=len(frames[-1]['agents']),max_free_step_displacement_m=max(steps),smoke_agents=r['smoke']['requested'],max_native_canonical_injection_position_error_m=max(c['position_error_m'] for c in r['estimated']['checks']),max_raw_visual_input_position_difference_m=max(c['raw_input_position_difference_m'] for c in r['estimated']['checks']),max_injection_velocity_error_mps=max(c['velocity_error_mps'] for c in r['estimated']['checks']),release_speed_changes_mps=[c['speed_change_mps'] for c in r['estimated']['release_checks']],source_state_sha256=hashlib.sha256((out/'estimated_state.json').read_bytes()).hexdigest())
(out/'verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
