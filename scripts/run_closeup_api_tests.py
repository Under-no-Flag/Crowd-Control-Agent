"""Test each native 4K sequence as soon as its 100 input frames are complete."""
import json,sys,subprocess,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];source=root/'artifacts/bund_reference/blender_closeup_4k';out=root/'artifacts/closeup_baidu';out.mkdir(exist_ok=True)
cfg=json.loads((source/'tracks.json').read_text());results=[]
for c in cfg['cameras']:
    last=source/'layered'/c['name']/'00099.png';started=time.monotonic()
    while True:
        if last.exists() and last.stat().st_size>1000:
            with last.open('rb') as stream:
                stream.seek(-12,2)
                if b'IEND' in stream.read():break
        if time.monotonic()-started>900:raise RuntimeError('Render readiness timed out: '+c['name'])
        time.sleep(2)
    log=out/(c['name']+'.log')
    with log.open('w',encoding='utf8') as stream:
        done=subprocess.run([sys.executable,str(root/'scripts/test_baidu_tracking.py'),'--camera',c['name'],'--frames-per-clip','100','--video-dir',str(source),'--frames-dir',str(source/'layered')],stdout=stream,stderr=subprocess.STDOUT)
    if done.returncode:raise RuntimeError('API test failed; see '+str(log))
    marker=next(line.split('BAIDU_TEST_RESULT ',1)[1] for line in log.read_text(encoding='utf8').splitlines() if line.startswith('BAIDU_TEST_RESULT '))
    result=json.loads(marker);run=Path(result['report']).parent
    subprocess.run([sys.executable,str(root/'scripts/summarize_baidu_tracking.py'),str(run)],check=True,stdout=subprocess.DEVNULL)
    report=json.loads((run/'report.json').read_text(encoding='utf8'))
    results.append(dict(camera=c['name'],report=str(run/'report.json'),result=report['clips'][0]))
    (out/'comparison.json').write_text(json.dumps(dict(success=len(results)==3,tests=results),ensure_ascii=False,indent=2),encoding='utf8')
    print('COMPLETED',c['name'],report['clips'][0].get('person_count_mean'),flush=True)
