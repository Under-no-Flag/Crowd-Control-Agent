"""Build a separate platform-loaded compatible pair with four native branches."""
import concurrent.futures,json,pathlib,sys,time,shutil
from run_paper_b_exploration import command,postprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/paper_b_stage1/platform_highload_stationary_20261115'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    path=BASE/'construction_status.json'
    if path.exists():raise RuntimeError('Do not overwrite registered runs')
    state=dict(phase='native',completed=[],budget=4,started=time.time())
    def save():path.write_text(json.dumps(state,indent=2),encoding='utf8')
    def run(i):
        command([sys.executable,ROOT/'scripts/paper_b_pilot.py','run','--experiment',BASE,'--branch',i],BASE/f'runner_{i}.log')
        print('NATIVE_COMPLETE',i,flush=True);return i
    save();shutil.copy2(__file__,BASE/'source_snapshot/run_paper_b_platform_highload.py')
    try:
        state['completed'].append(run(0));save()
        from shapely.geometry import shape,Point
        region=shape(load(BASE/'geometry/research_areas.json')['areas'][0]['geometry'])
        pre=load(BASE/'short/u0/r0/private_prestate.json')
        assert sum(a['floor']=='MainPlatform' and region.contains(Point(a['position'][0],a['position'][2])) for a in pre['actors'])>=4500,'Initial target-region load gate failed'
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for f in concurrent.futures.as_completed([pool.submit(run,i) for i in [1,2,3]]):state['completed'].append(f.result());save()
        state['phase']='audit';save()
        result=postprocess(dict(id='platform_highload',experiment=str(BASE)))
        from audit_paper_b_recovery import audit
        audit(BASE)
        from shapely.geometry import shape,Point
        region=shape(load(BASE/'geometry/research_areas.json')['areas'][0]['geometry']);loads=[]
        for p in load(BASE/'manifest.json')['branches']:
            spec=load(pathlib.Path(p));b=pathlib.Path(spec['output_dir']);pre=load(b/'private_prestate.json')
            platform=[a for a in pre['actors'] if a['floor']=='MainPlatform']
            target=sum(region.contains(Point(a['position'][0],a['position'][2])) for a in platform)
            assert len(platform)>=4500 and target>=4500
            loads.append(dict(scenario=spec['scenario_id'],control=spec['control_id'],total=len(pre['actors']),platform=len(platform),target_region=target,cohort=len(pre['cohort'])))
        state.update(phase='complete',finished=time.time(),loads=loads,comparisons=result['comparisons']);save()
        print('PLATFORM_COMPLETE',json.dumps(state),flush=True)
    except Exception as e:state.update(phase='failed',error=repr(e));save();raise
if __name__=='__main__':main()
