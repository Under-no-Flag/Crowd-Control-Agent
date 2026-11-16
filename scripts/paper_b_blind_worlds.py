"""Three spatially distinct 5000-person worlds; exact public-history gate."""
import argparse,copy,concurrent.futures,hashlib,json,os,random,shutil,sys,time
from pathlib import Path
import numpy as np
from shapely.geometry import shape,Point
from scipy.spatial import cKDTree
from paper_b_observations import project,history_rows
from paper_b_platform_seed import prepare as seed_prepare
from run_paper_b_exploration import command,CONSOLE
ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'artifacts/paper_b_stage1/platform_highload_stationary_20261115'
BASE=ROOT/'artifacts/paper_b_stage1/blind5000_20261115_v2'
WORLDS=['north_blind','south_blind','split_blind']
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def prepare():
    if BASE.exists():raise RuntimeError('Refuse overwrite')
    shutil.copytree(OLD/'geometry',BASE/'geometry')
    cfg=load(ROOT/'config/paper_b_platform_highload_stationary.json')
    region=shape(load(BASE/'geometry/research_areas.json')['areas'][0]['geometry'])
    safe=region.buffer(-.6);x0,z0,x1,z1=safe.bounds
    count=sum(safe.contains(Point(x,z)) for x in np.arange(x0,x1,.9) for z in np.arange(z0,z1,.9))
    seedcfg=copy.deepcopy(cfg);seedcfg['population']={'west_end':count,'henan_junction':0}
    seed=load(ROOT/seed_prepare(ROOT,BASE,seedcfg));points=np.asarray(seed['positions'])
    cameras=load(ROOT/'config/bund_reference.json')['cameras'];seen=np.zeros(count,bool)
    # Require a half-metre horizontal buffer outside every camera frustum.
    for c in cameras:
        for h in [1.,1.65]:
            for dx,dz in [(0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)]:seen|=project(c,points+[dx,h,dz])[1]
    blind=np.flatnonzero(~seen);visible=np.flatnonzero(seen)
    assert len(points)>=5000 and len(blind)>1000,(len(visible),len(blind))
    rng=random.Random(20261118);extra=list(blind);rng.shuffle(extra)
    need=max(0,4000-len(visible));common=np.r_[visible[:4000],extra[:need]].astype(int);pool=np.array(extra[need:])
    pool=pool[np.argsort(points[pool,2])];assert len(pool)>=1000
    choices={'north_blind':pool[:1000],'south_blind':pool[-1000:],'split_blind':np.r_[pool[:500],pool[-500:]]}
    cfg.update(cohort_limit=1,max_native_runs=6,notes=['Spatial blind-zone worlds: 4000 fixed people plus 1000 relocated invisible people.','Dwell and assigned exits unchanged across spatial worlds.','Not compatible with previous experiments; no future external inflow.'])
    cfg['spatial_worlds']=WORLDS;cfg['remaining_dwell_s']={'all_worlds':20}
    protocol=ROOT/'config/paper_b_blind5000.json';dump(protocol,cfg)
    manifest=load(OLD/'manifest.json');manifest.update(experiment_id=BASE.name,branches=[],native_run_limit=6,effective_protocol=cfg,status='development_spatial_blind')
    background=[random.Random(20261118+i).randint(60,1200) for i in range(5000)]
    placements={}
    for name,chosen in choices.items():
        xyz=points[np.r_[common,chosen]];assert cKDTree(xyz[:,[0,2]]).query(xyz[:,[0,2]],k=2)[0][:,1].min()>.899
        path=BASE/'geometry'/('population_'+name+'.json')
        dump(path,dict(positions=xyz.tolist(),background_remaining_s=background,wait_style='stand_still',floor='MainPlatform',meaning='4000 common + 1000 blind spatial alternatives'))
        placements[name]=dict(total=5000,common=4000,relocated=1000,blind_z_range=[float(xyz[4000:,2].min()),float(xyz[4000:,2].max())])
        for control in cfg['controls']:
            old=OLD/'short'/control/'r0';out=BASE/name/control/'r0';behavior=load(old/'behavior_config.json')
            behavior['geometry_layout']=str((BASE/'geometry/behavior_layout.json').relative_to(ROOT))
            dump(out/'behavior_config.json',behavior)
            spec=load(old/'run_config.json');spec.update(experiment_id=BASE.name,scenario_id=name,cohort_limit=1,remaining_dwell_s=20,behavior_config=str(out/'behavior_config.json'),output_dir=str(out),platform_seed_file=str(path))
            dump(out/'run_config.json',spec);manifest['branches'].append(str(out/'run_config.json'))
    names=[n for n in manifest['input_hashes'] if not n.startswith('artifacts/paper_b_stage1/') and n!='config/paper_b_platform_highload_stationary.json']
    names+=['config/paper_b_blind5000.json','scripts/paper_b_blind_worlds.py']
    names += [str(p.relative_to(ROOT)) for p in (BASE/'geometry').glob('*.json')]
    names += [str(p.relative_to(ROOT)) for p in BASE.glob('*/*/r0/*config.json')]
    manifest['input_hashes']={n:sha(ROOT/n) for n in names}
    for n in names:
        dest=BASE/'source_snapshot'/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,dest)
    dump(BASE/'manifest.json',manifest);dump(BASE/'placement_validation.json',dict(candidate_count=count,buffered_blind_candidates=len(blind),worlds=placements,seed=20261118))
    print(json.dumps(placements),flush=True)

def audit():
    from evaluate_paper_b_channels import evaluate
    m=load(BASE/'manifest.json');rows=[evaluate(BASE,i) for i in range(6)];specs=[load(p) for p in m['branches']]
    cameras=load(ROOT/'config/bund_reference.json')['cameras'];histories=[];loads=[]
    for spec,r in zip(specs,rows):
        b=Path(spec['output_dir']);pre=load(b/'private_prestate.json');actors=sorted(pre['actors'],key=lambda a:a['id'])
        assert len(actors)==5000 and all(a['floor']=='MainPlatform' for a in actors)
        hidden={a['id'] for a in actors[4000:]};hist=history_rows(b/'trajectories.csv',300,120)
        xyz=np.asarray([a['p'] for a in hist if a['native_id'] in hidden]);assert len(xyz)==122000
        assert not any(project(c,xyz+[0,h,0])[1].any() for c in cameras for h in [1,1.65]),'Relocated actor visible in native history'
        shared=[a for a in hist if a['native_id'] not in hidden];histories.append(hashlib.sha256(json.dumps(shared).encode()).hexdigest())
        checks=r['checks'];assert all(checks[k] for k in ['native_completed','source_unchanged','database_ok','expected_gate_events','population_conserved']) and not checks['forbidden_entries'] and not checks['outside_subset_agents']
        loads.append(dict(world=spec['scenario_id'],control=spec['control_id'],platform=len(actors),hidden=1000))
    assert len(set(histories))==1,'Common actors changed visible history'
    obs=[sha(Path(s['output_dir'])/'observation_bundle.json') for s in specs];assert len(set(obs))==1,'Public observation differs'
    keyed={(r['scenario'],r['control']):r for r in rows};effects={}
    for w in WORLDS:
        a,b=keyed[w,'u0'],keyed[w,'u78_up'];assert a['prestate_sha256']==b['prestate_sha256'] and a['demand_sha256']==b['demand_sha256']
        effects[w]=b['metrics']['mean_platform']-a['metrics']['mean_platform']
    assert all(sha(ROOT/n)==h for n,h in m['input_hashes'].items())
    assert load(BASE/'replay_sdk_verification.json')['success']
    report=dict(success=True,loads=loads,public_observations_equal=True,common_4000_history_equal=True,relocated_1000_invisible=True,full_private_histories_equal=False,effects=effects,effect_range=max(effects.values())-min(effects.values()),observation_records=len(load(Path(specs[0]['output_dir'])/'observation_bundle.json')['records']),independent_validation=False,branches=rows)
    dump(BASE/'spatial_evaluation.json',report)
    return report

def run():
    statepath=BASE/'execution_status.json'
    if statepath.exists():raise RuntimeError('Refuse duplicate coordinator')
    state=dict(phase='native',completed=[],budget=6);dump(statepath,state)
    def native(i):
        command([sys.executable,ROOT/'scripts/paper_b_pilot.py','run','--experiment',BASE,'--branch',i],BASE/f'runner_{i}.log');return i
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for f in concurrent.futures.as_completed([pool.submit(native,i) for i in range(6)]):
                i=f.result();state['completed'].append(i);dump(statepath,state);print('NATIVE_COMPLETE',i,flush=True)
        state['phase']='audit';dump(statepath,state)
        command(['G:/Blender/blender.exe','--background','--python',ROOT/'scripts/paper_b_visibility_blender.py','--','--experiment',BASE],BASE/'visibility.log')
        for p in load(BASE/'manifest.json')['branches']:
            b=Path(load(p)['output_dir']);command([sys.executable,ROOT/'scripts/verify_paper_b_observation_contract.py',b/'observation_bundle.json'],b/'observation_contract.log')
        command([CONSOLE,'--project',ROOT/'artifacts/bund_behavior/bund_behavior.mm','--scriptfile',ROOT/'scripts/verify_paper_b_replays_sdk.py'],BASE/'replay.log',dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(BASE)))
        report=audit();state.update(phase='complete',effects=report['effects']);dump(statepath,state);print('COMPLETE',json.dumps(state),flush=True)
    except Exception as e:
        state.update(phase='failed',error=repr(e));dump(statepath,state);raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','run','audit']);a=p.parse_args();globals()[a.action]()
