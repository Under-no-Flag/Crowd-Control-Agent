"""Reopen installed camera projects without invoking the native renderer."""
import json
import os
import traceback
import massmotion_11_0 as mm

ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
cfg=json.load(open(os.path.join(ROOT,'config','bund_reference.json')))
network=json.load(open(cfg['network_layout'],encoding='utf-8'))
project_dir=os.environ.get('BUND_CAMERA_PROJECT_DIR',cfg['output_dir'])
report=dict(success=False,projects=[])
p=None
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
try:
    for filename in ['bund_reference.mm','bund_reference_replay.mm']:
        path=os.path.join(project_dir,filename)
        p=mm.Project.open(path)
        bookmarks={b.get_name():b for b in p.get_bookmarks() if b.get_name().startswith('RW_camera_')}
        assert set(bookmarks)=={'RW_camera_'+c['name'] for c in cfg['cameras']}
        for c in cfg['cameras']:
            b=bookmarks['RW_camera_'+c['name']]
            viewpoint=b.get_viewpoint()
            assert max(abs(a-v) for a,v in zip(xyz(viewpoint.get_eye_point()),c['eye']))<1e-6
            assert max(abs(a-v) for a,v in zip(xyz(viewpoint.get_center_point()),c['target']))<1e-6
        connections={o.get_name():o for o in list(p.get_stairs())+list(p.get_ramps())}
        passage_checks=[]
        for group in network['channel_passages'].values():
            for name in group['connections']:
                connection=connections[name]
                assert connection.get_direction()==mm.ConnectionObjectDirection.TWO_WAY, name
                assert not connection.is_gated(), name
            passage_checks.append(dict(channel_id=group['channel_id'],connections=group['connections'],two_way=True,ungated=True))
        assert len(p.get_floors())==len(network['floors'])
        assert len(connections)==len(network['connections'])
        report['projects'].append(dict(project=path,reopened=True,camera_count=len(bookmarks),
                                       floors=len(p.get_floors()),stairs=len(p.get_stairs()),ramps=len(p.get_ramps()),passage_checks=passage_checks))
        p.close();p=None
    report['success']=True
except Exception:
    report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(project_dir,'camera_project_verification.json'),'w'),indent=2)
print('INSTALLED_CAMERA_PROJECTS',report['success'],report.get('error',''))
