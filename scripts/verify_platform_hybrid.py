"""Ownership, count conservation, packing and native checks; no reference truth."""
import json,hashlib,sqlite3,argparse,collections,xml.etree.ElementTree as ET,ast
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from hybrid_geometry import HybridGeometry,ROOT,hybrid_output
parser=argparse.ArgumentParser();parser.add_argument('--static-only',action='store_true');args=parser.parse_args()
out=hybrid_output();s=json.loads((out/'hybrid_initial_state.json').read_text());cfg=s['protocol'];h=HybridGeometry();samples=json.loads((out/'state_ensemble.json').read_text())['samples'];assert len(samples)==20
modes={r['id']:r['mode'] for r in s['regions']};ind_ids={a['estimated_id'] for a in s['individuals']};motion_ids={aid for g in s['groups'] for aid in g['motion_source_ids']};assert not(ind_ids&motion_ids)
assert s['consistency_checks']['count_mass_residual']==0 and s['consistency_checks']['individual_ids_unique']
if s['provenance'].get('count_source')=='dm-count':
    from prepare_dmcount_hybrid_counts import integrate_mass
    cfg_path=ROOT/'config/platform_hybrid.json';check_cfg=json.loads(cfg_path.read_text())
    for record in map(json.loads,(out/'count_responses.jsonl').read_text().splitlines()):
        assert hashlib.sha256(Path(record['density_file']).read_bytes()).hexdigest()==record['density_sha256']
        with np.load(record['density_file'],allow_pickle=False) as density:
            masses,audit=integrate_mass(density['count_mass'],int(density['stride']),check_cfg['image_x_edges'],check_cfg['image_y_edges'])
        assert np.allclose(masses,record['response']['area_counts'],rtol=0,atol=1e-8)
        assert abs(audit['mass_residual'])<1e-8 and audit==record['mass_accounting']
    assert s['consistency_checks']['parent_reconciliation']==[] and s['consistency_checks']['raw_parent_sum'] is None
minimum=1e9
for sample in samples:
    counts=collections.Counter();ids=set();P=[]
    for a in sample['agents']:
        assert a['estimated_id'] not in ids;ids.add(a['estimated_id']);p=a['position_m'];rid=a['ownership_region'];assert h.owner(p)==rid and h.visible(p)
        assert h.g.on_surface(a['surface'],p[0],p[2]) is not None
        if a['source_kind']=='observed_individual':assert modes[rid]=='INDIVIDUAL' and a['estimated_id'] in ind_ids
        else:assert modes[rid]=='GROUP' and a['estimated_id'].startswith('anonymous:');counts[a['group_id']]+=1
        assert np.isfinite(p+a['velocity_mps']).all();P.append(p)
    for gid,N in sample['group_counts'].items():assert counts[gid]==N
    assert len(sample['agents'])==len(ind_ids)+sum(sample['group_counts'].values())
    for posterior in sample['group_direction_mixtures'].values():assert abs(sum(posterior.values())-1)<1e-8
    if len(P)>1:minimum=min(minimum,float(cKDTree(P).query(P,k=2)[0][:,1].min()))
assert minimum>=cfg['minimum_body_distance_m']-1e-8
assert len(samples[0]['agents'])==s['consistency_checks']['modeled_population']
source_code=ast.parse((ROOT/'scripts/inject_platform_state_sdk.py').read_text());functions=ast.Module(body=[n for n in source_code.body if isinstance(n,ast.FunctionDef) and n.name in ['surface_y','native_request_surface']],type_ignores=[])
ns={'net':json.loads(Path('E:/MassMotion/Bund_v2038_20261109/config/network_layout.json').read_text(encoding='utf8'))};exec(compile(functions,'native_surface_regression','exec'),ns)
cached=json.loads((ROOT/'artifacts/platform_1000/initializer/first_injection_failed.json').read_text())
for c in cached['smoke']['checks']:assert ns['native_request_surface'](dict(surface=c['expected_surface'],position_m=c['geometry_projection']['input_position']))==c['expected_surface']
causal=json.loads((out/'causality_check/verification.json').read_text());assert causal['success'] and causal['hybrid_state_sha256']==hashlib.sha256((out/'hybrid_initial_state.json').read_bytes()).hexdigest()
depth_checks=[]
for p in [[80,3.124,-148],[78,3.124,-135],[65,3.888,-142],[70,3.888,-150]]:
    P=np.array(p);q=h.R@P+h.t;uv=h.K@q;u,v=(uv[:2]/uv[2]).astype(int);err=abs(float(h.depth[v,u])-q[2]);assert err<.015;depth_checks.append(float(err))
report=dict(success=True,phase='static_only' if args.static_only else 'complete',ensembles=20,sample0_agents=len(samples[0]['agents']),observed_individuals=len(ind_ids),anonymous_sample0=sum(samples[0]['group_counts'].values()),unexplained_observed_population=s['consistency_checks']['unexplained_observed_count'],minimum_body_distance_m=minimum,exclusive_population_ownership=True,count_conservation_residual=0,causal_cutoff_passed=True,static_depth_is_camera_forward_Z=True,static_depth_max_check_error_m=max(depth_checks),source_state_sha256=hashlib.sha256((out/'hybrid_initial_state.json').read_bytes()).hexdigest())
if not args.static_only:
    r=json.loads((out/'injection_report.json').read_text());assert r['success'],r.get('error');rows=samples[0]['agents'];checks={c['estimated_id']:c for c in r['estimated']['checks']};assert len(checks)==len(rows)
    canonicalizations=[]
    for a in rows:
        c=checks[a['estimated_id']];assert np.allclose(a['position_m'],c['geometry_projection']['input_position'],rtol=0,atol=1e-10);assert c['position_error_m']<.002 and c['velocity_error_mps']<.002 and c['expected_surface']==c['actual_surface']
        if a['surface']!=c['expected_surface']:
            hit=h.g.on_surface(c['expected_surface'],a['position_m'][0],a['position_m'][2]);assert a['surface'].startswith('Stair') and hit is not None and abs(hit[0][1]-a['position_m'][1])<1e-5
            canonicalizations.append(dict(id=a['estimated_id'],input_surface=a['surface'],native_surface=c['actual_surface']))
    assert r['smoke']['requested']==20 and all(r['smoke'][k] for k in ['pass_position','pass_velocity','pass_surface'])
    smoke_path=Path(r['smoke_evidence_reused_from']).parent/'InjectionSmoke.mmdb'
    for path in [smoke_path,out/'PlatformEstimated.mmdb']:
        with sqlite3.connect(path) as db:assert db.execute('pragma quick_check').fetchone()[0]=='ok'
    with sqlite3.connect(out/'PlatformEstimated.mmdb') as db:assert db.execute('select count(*) from AgentInfo').fetchone()[0]==len(rows)
    frames=json.loads((out/'initialized_prediction.json').read_text());assert len(frames)==150 and abs(frames[-1]['global_time_s']-119.8)<1e-6
    previous={c['native_id']:c['position'] for c in checks.values()};steps=[]
    for f in frames:
        current={}
        for a in f['agents']:
            assert np.isfinite(a['position']+a['velocity']).all()
            if a['id'] in previous:steps.append(float(np.linalg.norm(np.array(a['position'])-previous[a['id']])))
            current[a['id']]=a['position']
        previous=current
    assert max(steps)<1
    original=ET.parse('E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm').getroot().find('Objects');replay=ET.parse(out/'platform_initialized_replay.mm').getroot().find('Objects')
    def normalize(e):return (e.tag,tuple(sorted(e.attrib.items())),(e.text or '').strip(),tuple(normalize(c) for c in e))
    for ob in original:assert normalize(ob)==normalize(replay.find(ob.tag)),ob.tag
    actual_db=ET.parse(out/'platform_initialized_replay.mm').getroot().find('Objects/PlatformEstimated/Attributes/AttrSimulationRunDatabaseFileName/Data').get('v');assert Path(actual_db).resolve()==(out/'PlatformEstimated.mmdb').resolve()
    report.update(native_injection_passed=True,smoke_passed=20,smoke_evidence_reused=True,canonicalizations=canonicalizations,forecast_frames=150,forecast_first_agents=len(frames[0]['agents']),forecast_last_agents=len(frames[-1]['agents']),max_free_step_displacement_m=max(steps),max_injection_velocity_error_mps=max(c['velocity_error_mps'] for c in checks.values()),max_raw_to_native_position_difference_m=max(c['raw_input_position_difference_m'] for c in checks.values()),original_objects_preserved=True,native_database_link_valid=True)
(out/('static_verification.json' if args.static_only else 'verification.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
