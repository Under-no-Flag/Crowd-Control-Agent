"""Measure native-process memory with Windows peak counters and sampled traces."""
import argparse,csv,json,os,subprocess,time
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--variant',choices=['dense','sparse'],required=True)
args=parser.parse_args();out=ROOT/'artifacts/behavior_memory'/args.variant;out.mkdir(parents=True,exist_ok=True)
project=out/'bund_behavior.mm';layout=out/'layout.json';env=os.environ.copy()
env.update(BUND_BENCH_PROJECT=str(project),BUND_BENCH_LAYOUT=str(layout),BUND_BENCH_DIR=str(out))
cmd=['C:/Program Files/Oasys/MassMotion 11.0/MassMotionConsole.exe','--project',str(project),'--scriptfile',str(ROOT/'scripts/benchmark_behavior_memory_sdk.py')]
start=time.monotonic();peak_rss=peak_private=peak_commit=0;samples=0
with (out/'native.log').open('wb') as log,(out/'memory_samples.csv').open('w',newline='') as stream:
    process=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);native=psutil.Process(process.pid)
    writer=csv.writer(stream);writer.writerow(['elapsed_s','working_set_bytes','private_bytes','os_peak_working_set_bytes','os_peak_commit_bytes','system_available_bytes'])
    while process.poll() is None:
        try:
            m=native.memory_info();os_peak=getattr(m,'peak_wset',m.rss);private=getattr(m,'private',m.vms);commit=getattr(m,'peak_pagefile',m.vms)
            peak_rss=max(peak_rss,m.rss,os_peak);peak_private=max(peak_private,private);peak_commit=max(peak_commit,commit)
            writer.writerow([round(time.monotonic()-start,3),m.rss,private,os_peak,commit,psutil.virtual_memory().available]);samples+=1
            if samples%10==0:stream.flush()
        except psutil.NoSuchProcess:break
        time.sleep(.2)
    code=process.wait()
native_report=json.loads((out/'native_report.json').read_text())
report=dict(success=code==0 and native_report['success'],variant=args.variant,scope='native initialization plus one empty step; no agent-motion memory comparison',command=cmd,exit_code=code,peak_working_set_bytes=peak_rss,peak_private_bytes=peak_private,peak_commit_bytes=peak_commit,peak_working_set_GiB=peak_rss/2**30,peak_private_GiB=peak_private/2**30,peak_commit_GiB=peak_commit/2**30,sampling_interval_s=.2,samples=samples,wall_seconds=time.monotonic()-start,native=native_report)
(out/'memory_report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
raise SystemExit(0 if report['success'] else 1)
