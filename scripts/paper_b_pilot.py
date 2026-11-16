"""Prepare and run isolated, bounded Paper B development branches."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import psutil

ROOT=Path(__file__).resolve().parents[1]
CONSOLE=Path('C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe')

def dump(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare(base,protocol):
    from paper_b_prepare import prepare as prepare_configured
    prepare_configured(ROOT,base,protocol)

def run(base,index):
    manifest=json.loads((base/'manifest.json').read_text(encoding='utf8'))
    if not 0<=index<len(manifest['branches']):raise ValueError('Unknown branch index')
    for name,expected in manifest['input_hashes'].items():
        if sha(ROOT/name)!=expected:raise ValueError('Frozen source drift: '+name)
    path=Path(manifest['branches'][index]);spec=json.loads(path.read_text(encoding='utf8'));out=Path(spec['output_dir'])
    if (out/'process_report.json').exists() or (out/'run_report.json').exists():raise ValueError('No overwriting runs')
    claims=base/'run_claims';claims.mkdir(exist_ok=True)
    if len(list(claims.glob('*.json')))>=manifest['native_run_limit']:raise ValueError('Native run budget exhausted')
    # Atomic bounded slots; a separate branch claim prevents duplicate launches.
    slots=manifest.get('effective_protocol',{}).get('max_concurrent_runs',1);lock=None
    if psutil.virtual_memory().available<12*2**30:raise RuntimeError('Less than 12 GiB available; do not launch another native run')
    for slot in range(slots):
        candidate=base/('native_run_'+str(slot)+'.lock')
        try:
            with candidate.open('x',encoding='utf8') as stream:json.dump(dict(pid=os.getpid(),branch=index),stream)
            lock=candidate;break
        except FileExistsError:continue
    if lock is None:raise RuntimeError('All native simulation slots occupied')
    try:
        with (claims/(str(index)+'.json')).open('x',encoding='utf8') as stream:json.dump(dict(run_config=str(path),started_at_unix=time.time()),stream)
    except Exception:
        lock.unlink();raise
    env=dict(os.environ,BUND_REPO=str(ROOT),BUND_BEHAVIOR_PRESET='mixed_controls',PAPER_B_RUN_CONFIG=str(path))
    command=[str(CONSOLE),'--project',str(ROOT/'artifacts/bund_behavior/bund_behavior.mm'),'--scriptfile',str(ROOT/'scripts/run_bund_behavior_sdk.py')]
    started=time.time();peak=0;minimum_free=psutil.virtual_memory().available
    process=None
    try:
        with (out/'console.log').open('w',encoding='utf8') as log:
            process=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            native=psutil.Process(process.pid)
            while process.poll() is None:
                try:peak=max(peak,native.memory_info().rss)
                except psutil.NoSuchProcess:pass
                minimum_free=min(minimum_free,psutil.virtual_memory().available)
                time.sleep(.5)
    except BaseException as error:
        if process is not None and process.poll() is None:
            process.terminate()
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:process.kill();process.wait()
        dump(out/'process_report.json',dict(success=False,error=repr(error),elapsed_s=time.time()-started,
                                          exit_code=process.returncode if process else None,command=command))
        raise
    finally:
        lock.unlink()
    result=dict(command=command,exit_code=process.returncode,elapsed_s=time.time()-started,peak_working_set_bytes=peak,
                minimum_free_memory_bytes=minimum_free,source_unchanged=all(sha(ROOT/n)==h for n,h in manifest['input_hashes'].items()))
    dump(out/'process_report.json',result)
    report=json.loads((out/'run_report.json').read_text(encoding='utf8')) if (out/'run_report.json').exists() else {}
    print(json.dumps(dict(branch=index,process=result,simulation=report),ensure_ascii=False),flush=True)
    if process.returncode or not report.get('success') or not result['source_unchanged']:raise RuntimeError('Failed native branch')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','run']);p.add_argument('--experiment',required=True,type=Path);p.add_argument('--branch',type=int,default=0)
    p.add_argument('--config',type=Path,default=ROOT/'config/paper_b_stage1_development.json')
    args=p.parse_args();base=args.experiment.resolve()
    if not base.is_relative_to(ROOT/'artifacts/paper_b_stage1'):raise ValueError('Output must be in artifacts/paper_b_stage1')
    (prepare(base,args.config) if args.action=='prepare' else run(base,args.branch))
