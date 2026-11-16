"""Execute the preregistered, bounded configuration exploration and its audits."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/paper_b_stage1/exploration_20261115'
CONSOLE=Path('C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe')

def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')

def command(args,log,env=None):
    with Path(log).open('w',encoding='utf8') as stream:
        result=subprocess.run([str(a) for a in args],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    Path(str(log)+'.exit.txt').write_text(str(result.returncode),encoding='utf8')
    if result.returncode:raise RuntimeError('Command failed; inspect '+str(log))

def postprocess(case):
    b=Path(case['experiment']);manifest=load(b/'manifest.json')
    old=ROOT/'artifacts/paper_b_stage1/channels4_8_20261114_v1/geometry'
    assert load(old/'behavior_layout.json')['network']['floors']==load(b/'geometry/behavior_layout.json')['network']['floors']
    shutil.copy2(old/'coverage_samples.json',b/'geometry/coverage_samples.json')
    dump(b/'geometry/coverage_provenance.json',dict(source=str(old/'coverage_samples.json'),floor_geometry_equal=True,
         sha256=hashlib.sha256((old/'coverage_samples.json').read_bytes()).hexdigest()))
    command(['G:/Blender/blender.exe','--background','--python',ROOT/'scripts/paper_b_visibility_blender.py','--','--experiment',b],b/'visibility_final.log')
    for p in manifest['branches']:
        out=Path(load(p)['output_dir'])
        command([sys.executable,ROOT/'scripts/verify_paper_b_observation_contract.py',out/'observation_bundle.json'],out/'observation_contract.log')
    command([sys.executable,ROOT/'scripts/evaluate_paper_b_channels.py','--experiment',b],b/'evaluation_final.log')
    env=dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(b))
    command([CONSOLE,'--project',ROOT/'artifacts/bund_behavior/bund_behavior.mm','--scriptfile',ROOT/'scripts/verify_paper_b_replays_sdk.py'],b/'replay_sdk_verification.log',env)
    command([sys.executable,ROOT/'scripts/verify_paper_b_channels_closeout.py','--experiment',b],b/'closeout.log')
    result=load(b/'supplement_evaluation.json')
    assert result['engineering_checks_pass'] and load(b/'closeout_verification.json')['success']
    print('CASE_VERIFIED',case['id'],json.dumps(result['comparisons']),flush=True)
    return result

def main():
    suite=load(BASE/'exploration_manifest.json');status_path=BASE/'execution_status.json'
    if status_path.exists():raise RuntimeError('Execution already registered; inspect existing evidence before resuming')
    status=dict(phase='waiting_for_benchmark',completed=[],verified=[],reservations=[dict(case='e1_population',branch=0)],started_unix=time.time())
    lock=threading.Lock();failed=threading.Event()
    def persist():dump(status_path,status)
    snapshot=BASE/'suite_source_snapshot';snapshot.mkdir(exist_ok=True);shutil.copy2(__file__,snapshot/Path(__file__).name)
    persist()
    try:
        first=Path(suite['cases'][0]['experiment'])/'short/u0/r0'
        while not (first/'process_report.json').exists():time.sleep(5)
        benchmark=load(first/'process_report.json');assert benchmark['exit_code']==0 and load(first/'run_report.json')['success']
        status['benchmark']=benchmark;status['completed'].append(dict(case='e1_population',branch=0))
        if benchmark['elapsed_s']>suite['slow_baseline_threshold_seconds']:
            raise RuntimeError('Benchmark exceeded registered threshold; assess 1 s sensitivity before scheduling further runs')
        status['phase']='screening';status['dt_decision']='Keep native 0.2 s; benchmark below 900 s';persist()
        def job(case,index):
            with lock:
                if failed.is_set():raise RuntimeError('Stopped after another branch failure')
                if len(status['reservations'])>=suite['native_attempt_budget']:raise RuntimeError('Global budget exhausted')
                if shutil.disk_usage(ROOT).free<20*2**30:raise RuntimeError('Less than 20 GiB free disk')
                status['reservations'].append(dict(case=case['id'],branch=index));persist()
            try:
                command([sys.executable,ROOT/'scripts/paper_b_pilot.py','run','--experiment',case['experiment'],'--branch',index],
                        Path(case['experiment'])/('runner_'+str(index)+'.log'))
            except Exception:
                failed.set();raise
            with lock:
                status['completed'].append(dict(case=case['id'],branch=index));persist()
            print('BRANCH_COMPLETE',case['id'],index,flush=True)
            return case
        results={}
        def execute(cases,skip_first=False):
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                futures=[pool.submit(job,c,i) for c in cases for i in range(4) if not (skip_first and c['id']=='e1_population' and i==0)]
                for future in concurrent.futures.as_completed(futures):
                    c=future.result()
                    with lock:done=sum(r['case']==c['id'] for r in status['completed'])
                    if done==4 and c['id'] not in results:
                        results[c['id']]=postprocess(c)
                        with lock:status['verified'].append(c['id']);persist()
        execute(suite['cases'],True)
        ranking=[(max(abs(v['difference_of_effects_mean_people']) for v in results[c['id']]['comparisons'].values()),c) for c in suite['cases']]
        maximum,best=max(ranking,key=lambda row:row[0])
        selection=dict(selected_case=best['id'],maximum_absolute_D=maximum,target=suite['large_difference_target_people'],selection_rule=suite['selection'])
        dump(BASE/'selection_decision.json',selection)
        if maximum>=suite['large_difference_target_people']:
            cfg=load(best['config']);cfg['native_seed']=suite['seed_confirmation'];cfg['notes'].append('Second seed development check selected by preregistered maximum absolute D; not an independent world pair.')
            config=ROOT/'config/paper_b_explore_confirmation.json';dump(config,cfg)
            c=dict(id='confirmation',config=str(config),experiment=str(BASE/'confirmation'))
            dump(BASE/'confirmation_manifest.json',dict(case=c,selected_from=best['id'],native_seed=cfg['native_seed']))
            command([sys.executable,ROOT/'scripts/paper_b_pilot.py','prepare','--experiment',c['experiment'],'--config',config],BASE/'confirmation_prepare.log')
            status['phase']='second_seed_check';persist();execute([c])
        status['phase']='complete';status['finished_unix']=time.time();persist()
        dump(BASE/'exploration_results.json',dict(status='development_exploration_complete',selection=selection,
             cases={k:{n:v for n,v in r.items() if n!='branches'} for k,r in results.items()},
             native_attempts_reserved=len(status['reservations']),independent_validation_complete=False))
        print('EXPLORATION_COMPLETE',len(status['reservations']),flush=True)
    except Exception as error:
        failed.set();status.update(phase='failed',error=repr(error),finished_unix=time.time());persist();raise

if __name__=='__main__':main()
