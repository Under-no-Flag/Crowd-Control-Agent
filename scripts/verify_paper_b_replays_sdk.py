"""Read-only reopening of all pilot replays and current user camera bookmarks."""
import json,os,traceback,xml.etree.ElementTree as ET
import massmotion_11_0 as mm
ROOT=os.environ['BUND_REPO'];base=os.environ['PAPER_B_EXPERIMENT'];p=None
report=dict(success=False,projects=[],simulation_runs_started=0)
try:
    cameras=json.load(open(os.path.join(ROOT,'config/bund_reference.json'),encoding='utf8'))['cameras']
    manifest=json.load(open(os.path.join(base,'manifest.json'),encoding='utf8'))
    for spec_path in manifest['branches']:
        spec=json.load(open(spec_path,encoding='utf8'));path=os.path.join(spec['output_dir'],'bund_behavior_replay.mm')
        p=mm.Project.open(path);bookmarks={b.get_name():b for b in p.get_bookmarks()};xml=ET.parse(path).getroot().find('Objects')
        for c in cameras:
            name='RW_camera_'+c['name'];vp=bookmarks[name].get_viewpoint()
            for key,v in [('eye',vp.get_eye_point()),('target',vp.get_center_point()),('up',vp.get_up_direction())]:
                assert max(abs(a-b) for a,b in zip([v.get_x(),v.get_y(),v.get_z()],c[key]))<2e-6,(name,key)
            actual={e.tag:e.get('v') for e in xml.find(name+'/Attributes/AttrBookmarkViewpoint/Data')}
            assert actual==c['native_viewpoint'],name
        assert len(p.get_simulation_runs())>0
        if 'warmup_requests' in manifest.get('effective_protocol',{}):
            from pathlib import Path
            native_run=p.get_simulation_run('GuidedVisitReplay')
            branch=Path(spec['output_dir'])
            assert native_run.is_connected() and (branch/native_run.get_database_file_name()).resolve()==(branch/'behavior.mmdb').resolve()
            assert p.get_frame_rate()==manifest['effective_protocol']['native_hz']
        if 'frame_rate' in manifest.get('effective_protocol',{}):
            assert p.get_frame_rate()==manifest['effective_protocol']['frame_rate'],'Replay frame rate mismatch'
        if manifest.get('effective_protocol',{}).get('schema_version')==2:
            assert len(p.get_journeys())==0,'Old source journeys remain in subset replay'
        report['projects'].append(dict(path=path,matched_cameras=len(cameras),native_reopen=True,journeys=len(p.get_journeys())));p.close();p=None
    report['success']=True
except Exception:report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(base,'replay_sdk_verification.json'),'w'),indent=2)
print('REPLAY_AUDIT',report['success'],report.get('error',''))
