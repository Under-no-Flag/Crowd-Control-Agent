"""Rebuild camera bookmarks and reopen installed projects against user viewpoints."""
import os,sys,json,traceback,xml.etree.ElementTree as ET
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');sys.path.insert(0,os.path.join(ROOT,'scripts'))
from reference_camera_sdk import add_camera_bookmarks,patch_camera_fovs
cfg=json.load(open(os.path.join(ROOT,'config/bund_reference.json'),encoding='utf8'));cameras=cfg['cameras'];out=os.path.join(ROOT,'artifacts/camera_import_20261114');p=None;report=dict(success=False,projects=[])
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
try:
    source=os.path.join(ROOT,'artifacts/bund_behavior/bund_behavior.mm');p=mm.Project.open(source)
    for b in list(p.get_bookmarks()):p.remove_and_delete_object(b.get_name())
    add_camera_bookmarks(mm,p,cameras);rebuilt=os.path.join(out,'camera_rebuild.mm');p.save(rebuilt);p.close();p=None;patch_camera_fovs(rebuilt,cameras)
    paths=[rebuilt]+[r['project'] for r in json.load(open(os.path.join(out,'import_report.json')))['projects']]
    for path in paths:
        p=mm.Project.open(path);bookmarks={b.get_name():b for b in p.get_bookmarks()};xml=ET.parse(path).getroot().find('Objects')
        for c in cameras:
            name='RW_camera_'+c['name'];vp=bookmarks[name].get_viewpoint()
            for key,v in [('eye',vp.get_eye_point()),('target',vp.get_center_point()),('up',vp.get_up_direction())]:assert max(abs(a-b) for a,b in zip(xyz(v),c[key]))<2e-6,(name,key)
            actual={e.tag:e.get('v') for e in xml.find(name+'/Attributes/AttrBookmarkViewpoint/Data')};assert actual==c['native_viewpoint'],name
            assert bookmarks[name].get_apply_viewpoint(),name
        report['projects'].append(dict(path=path,matched_cameras=23,eye_target_up_fov_and_projection_match=True));p.close();p=None
    report['success']=True
except Exception:report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(out,'sdk_verification.json'),'w'),indent=2)
print('MANUAL_CAMERAS',report['success'],report.get('error',''))
