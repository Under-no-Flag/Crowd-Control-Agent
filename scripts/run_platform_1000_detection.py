"""Run one fresh cloud tracking case; record paths without credentials."""
import json,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'artifacts/platform_1000';log=out/'detection.log'
with log.open('w',encoding='utf8') as stream:
    run=subprocess.run([sys.executable,str(root/'scripts/test_baidu_tracking.py'),'--camera','02_platform34','--frames-per-clip','100','--video-dir',str(out/'blender'),'--frames-dir',str(out/'blender/layered')],stdout=stream,stderr=subprocess.STDOUT)
lines=log.read_text(encoding='utf8').splitlines();markers=[l.split('BAIDU_TEST_RESULT ',1)[1] for l in lines if l.startswith('BAIDU_TEST_RESULT ')]
if not markers:raise RuntimeError('No cloud result marker; inspect detection.log')
marker=json.loads(markers[-1]);report=json.loads(Path(marker['report']).read_text(encoding='utf8'))
tests=[dict(camera=c['name'],report=marker['report'],result=c) for c in report['clips']]
(out/'comparison.json').write_text(json.dumps(dict(success=report['success'],tests=tests),indent=2))
print(json.dumps(marker));raise SystemExit(run.returncode)
