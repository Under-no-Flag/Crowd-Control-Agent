"""Reopen visitor projects and check persisted cameras, gates and journey counts."""
import json,os,traceback,xml.etree.ElementTree as ET
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
out=os.path.join(ROOT,'artifacts/bund_behavior');cfg=json.load(open(os.path.join(ROOT,'config/bund_behavior.json')))
layout=json.load(open(os.path.join(ROOT,cfg['geometry_layout']),encoding='utf8'))
build=json.load(open(os.path.join(out,'build_report.json')));p=None;report=dict(success=False,projects=[])
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
try:
    paths=[os.path.join(out,'bund_behavior.mm')]+[os.path.join(out,preset,'bund_behavior_replay.mm') for preset in cfg['presets']]
    for path in paths:
        p=mm.Project.open(path);xml=ET.parse(path).getroot().find('Objects')
        bookmarks={b.get_name():b for b in p.get_bookmarks() if b.get_name().startswith('RW_camera_')}
        assert len(bookmarks)==23
        for camera in layout['cameras']:
            name='RW_camera_'+camera['name'];vp=bookmarks[name].get_viewpoint()
            assert max(abs(a-b) for a,b in zip(xyz(vp.get_eye_point()),camera['eye']))<1e-6,name
            assert max(abs(a-b) for a,b in zip(xyz(vp.get_center_point()),camera['target']))<1e-6,name
            assert abs(float(xml.find(name+'/Attributes/AttrBookmarkViewpoint/Data/VerticalFov').get('v'))-camera['vertical_fov_deg'])<1e-6,name
        connections={o.get_name():o for o in list(p.get_stairs())+list(p.get_ramps())}
        for name in build['gated_connections']:
            assert connections[name].is_gated(),name
            assert xml.find(name+'/Attributes/AttrCEActorGateDefaultState/Data/EnumString').get('v')=='CommandOpen',name
        assert len(p.get_floors())==len(layout['network']['floors'])
        assert len(p.get_stairs())+len(p.get_ramps())==len(layout['network']['connections'])
        assert len(p.get_journeys())==12
        report['projects'].append(dict(path=path,reopened=True,reference_cameras=23,native_journeys=12,floors=len(p.get_floors()),connections=len(layout['network']['connections']),gate_defaults_open=True))
        p.close();p=None
    report['success']=True
except Exception:report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(out,'project_verification.json'),'w'),indent=2)
print('BEHAVIOR_PROJECTS',report['success'],report.get('error',''))
