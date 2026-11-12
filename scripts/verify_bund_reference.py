"""Validate native evidence, produce H.264 deliverables and provenance."""
import collections, csv, hashlib, json, math, sqlite3, subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

root=Path(__file__).resolve().parents[1]
cfg=json.loads((root/'config/bund_reference.json').read_text())
out=Path(cfg['output_dir'])
load=lambda name:json.loads((out/name).read_text())
run=load('run_report.json');render=load('render_report.json')
exit_codes={stage:int((out/(stage+'_exit_code.txt')).read_text().strip()) for stage in ['build','run','render']}
assert exit_codes['build']==0 and exit_codes['run']==0,exit_codes
assert exit_codes['render'] in [0,-1073741819],exit_codes
assert run['success'],run
assert not run['issues'],run['issues']
assert render['success'],render
assert run['exit_status_counts']['success']+run['active_at_end']==sum(r['count'] for r in cfg['routes'])
assert all(r['observed']==r['expected'] for r in run['route_checks'])
assert run['all_channels_02_10_both_directions']
assert {(r['channel_id'],r['direction']) for r in run['channel_checks']}=={(c,d) for c in range(2,11) for d in ['up','down']}
assert all(r['expected']==r['observed']==r['crossed']==r['successful_exits'] for r in run['channel_checks'])
with sqlite3.connect('file:'+str(out/'reference.mmdb').replace('\\','/')+'?mode=ro',uri=True) as db:
    assert db.execute('PRAGMA quick_check').fetchone()[0]=='ok'

def canonical(ob):
    return (ob.tag,sorted(ob.attrib.items()),(ob.text or '').strip(),[canonical(c) for c in ob])
original=ET.parse(cfg['source_project']).getroot().find('Objects')
built=ET.parse(out/'bund_reference.mm').getroot().find('Objects')
modified=set(cfg['network_revision']['modified_original_objects'])
preserved=[ob for ob in original if ob.tag not in modified]
assert all(canonical(ob)==canonical(built.find(ob.tag)) for ob in preserved)
rows=0;ids=set();last=-1
with (out/'trajectories.csv').open(newline='') as stream:
    for r in csv.DictReader(stream):
        t=float(r['time_s']);assert t>=last;last=t
        assert all(math.isfinite(float(r[k])) for k in ['x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps'])
        assert float(r['speed_mps'])>=0
        ids.add(int(r['agent_id']));rows+=1
assert rows==run['trajectory_rows'] and len(ids)==run['created']
snapshot=load('initial_state.json');truth=load('hidden_truth.json')
assert snapshot['metadata']['available_at_s']<=snapshot['metadata']['issue_time_s']
assert len(snapshot['agents'])==len(truth['agents'])>0
assert all(not a['destination_observed'] and a['destination_posterior'] is None for a in snapshot['agents'])

movies=[]
for camera in cfg['cameras']:
    avi=out/(camera['name']+'_native.mp4');mp4=out/(camera['name']+'.mp4')
    subprocess.run(['ffmpeg','-y','-xerror','-i',str(avi),'-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(mp4)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(mp4)]))
    video=next(s for s in probe['streams'] if s['codec_type']=='video')
    assert abs(float(probe['format']['duration'])-camera['duration'])<.2
    assert (video['width'],video['height'])==(1280,720)
    assert int(video['nb_frames'])==camera['duration']*25
    fov=camera.get('vertical_fov_deg',30.0)
    fy=360/math.tan(math.radians(fov/2))
    movies.append(dict(file=mp4.name,width=video['width'],height=video['height'],fps=video['r_frame_rate'],duration_s=float(probe['format']['duration']),simulation_start_s=camera['start'],camera=camera,vertical_fov_degrees=fov,ideal_pinhole_K=[[fy,0,640],[0,fy,360],[0,0,1]],calibration_note='Ideal centered perspective convention, zero distortion; verify against projected landmarks before video inversion.'))
    subprocess.run(['ffmpeg','-y','-ss','10','-i',str(mp4),'-frames:v','1',str(out/(camera['name']+'_midpoint.png'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):h.update(block)
    return h.hexdigest()
files=[Path(cfg['source_project']),out/'bund_reference.mm',out/'reference.mmdb',out/'trajectories.csv']+[out/m['file'] for m in movies]
report=dict(success=True,native_exit_codes=exit_codes,render_shutdown_warning=('MassMotion returned 0xC0000005 after all recordings completed; independent media validation passed.' if exit_codes['render'] else None),source_objects_preserved=len(preserved),source_objects_revised=sorted(modified),network_revision=cfg['network_revision'],sqlite_quick_check='ok',trajectory_rows=rows,agents=len(ids),native_run=run,clips=movies,sha256={str(f):sha(f) for f in files},snapshot_agents=len(snapshot['agents']),massmotion_version='11.0.12.0')
(out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('VERIFIED',len(ids),'agents;',rows,'trajectory rows;',len(movies),'videos')
