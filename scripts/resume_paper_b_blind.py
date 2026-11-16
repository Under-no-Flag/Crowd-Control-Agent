"""Resume unfinished spatial branches in a detached, bounded local coordinator."""
import concurrent.futures,json,os,sys
from pathlib import Path
from paper_b_blind_worlds import BASE,ROOT,load,dump,audit
from run_paper_b_exploration import command,CONSOLE
def main():
    m=load(BASE/'manifest.json');state=dict(phase='native',completed=[],budget=m['native_run_limit'])
    def save():dump(BASE/'execution_status.json',state)
    pending=[]
    for i,p in enumerate(m['branches']):
        b=Path(load(p)['output_dir'])
        if (b/'process_report.json').exists() and load(b/'process_report.json').get('exit_code')==0 and load(b/'run_report.json').get('success'):state['completed'].append(i)
        else:pending.append(i)
    def native(i):
        command([sys.executable,ROOT/'scripts/paper_b_pilot.py','run','--experiment',BASE,'--branch',i],BASE/f'runner_{i}.log');return i
    save()
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for f in concurrent.futures.as_completed([pool.submit(native,i) for i in pending]):
                state['completed'].append(f.result());save();print(state,flush=True)
        state['phase']='audit';save()
        command(['G:/Blender/blender.exe','--background','--python',ROOT/'scripts/paper_b_visibility_blender.py','--','--experiment',BASE],BASE/'visibility.log')
        for p in m['branches']:
            b=Path(load(p)['output_dir']);command([sys.executable,ROOT/'scripts/verify_paper_b_observation_contract.py',b/'observation_bundle.json'],b/'observation_contract.log')
        command([CONSOLE,'--project',ROOT/'artifacts/bund_behavior/bund_behavior.mm','--scriptfile',ROOT/'scripts/verify_paper_b_replays_sdk.py'],BASE/'replay.log',dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(BASE)))
        r=audit();state.update(phase='complete',effects=r['effects']);save();print(state,flush=True)
    except Exception as e:state.update(phase='failed',error=repr(e));save();raise
if __name__=='__main__':main()
