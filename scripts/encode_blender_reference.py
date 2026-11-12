"""Encode and validate the three Blender sequences without replacing native files."""
import json,subprocess,hashlib,argparse
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'artifacts/bund_reference/blender'
parser=argparse.ArgumentParser();parser.add_argument('--data-dir',type=Path);args=parser.parse_args()
if args.data_dir:out=args.data_dir.resolve()
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):h.update(block)
    return h.hexdigest()
native=json.loads((out.parent/'verification.json').read_text())
for path,digest in native['sha256'].items():
    if path.endswith('trajectories.csv') or path.endswith('.mm'):
        assert sha(Path(path))==digest,'Native source changed: '+path
cfg=json.loads((out/'tracks.json').read_text());clips=[]
for c in cfg['cameras']:
    frames=out/'layered'/c['name']
    fps=cfg.get('fps',25);count=c['duration']*fps;resolution=cfg.get('resolution',[1280,720])
    for i in range(count):
        f=frames/('%05d.png'%i)
        assert f.exists() and f.stat().st_size>1000,'Missing frame '+str(f)
        with f.open('rb') as stream:
            stream.seek(-12,2);assert b'IEND' in stream.read(),'Incomplete PNG '+str(f)
    dest=out/(c['name']+'_blender.mp4')
    subprocess.run(['ffmpeg','-y','-xerror','-framerate',str(fps),'-start_number','0','-i',str(frames/'%05d.png'),'-frames:v',str(count),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(dest)]));v=next(s for s in probe['streams'] if s['codec_type']=='video')
    assert int(v['nb_frames'])==count and [v['width'],v['height']]==resolution
    assert abs(float(probe['format']['duration'])-20)<.05
    subprocess.run(['ffmpeg','-y','-xerror','-ss','10','-i',str(dest),'-frames:v','1',str(out/(c['name']+'_midpoint.png'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    clips.append(dict(file=str(dest),camera=c,frames=count,fps=fps,duration=c['duration'],resolution=resolution,sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
    print('VERIFIED',dest)
(out/'video_verification.json').write_text(json.dumps(dict(success=True,clips=clips,animation='root motion of static scanned people; no skeletal gait',rendering='Eevee static environment plus depth-tested animated people; dynamic shadows onto environment omitted',source_trajectories=cfg['source_csv'],source_sha256=sha(Path(cfg['source_csv'])),people_asset_sha256=sha(Path('E:/MassMotion/Bund_v2038_20261109/illustration/assets/people_ready.blend'))),indent=2),encoding='utf8')
