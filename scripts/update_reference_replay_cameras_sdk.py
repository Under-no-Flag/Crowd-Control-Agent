"""Update saved replay camera bookmarks while retaining the recorded simulation."""
import copy
import hashlib
import json
import os
import traceback
import sys
import xml.etree.ElementTree as ET
import massmotion_11_0 as mm

ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
sys.path.insert(0,os.path.join(ROOT,'scripts'))
from reference_camera_sdk import add_camera_bookmarks,patch_camera_fovs
cfg=json.load(open(os.path.join(ROOT,'config','bund_reference.json')))
source=os.environ.get('BUND_REPLAY_SOURCE',os.path.join(cfg['output_dir'],'bund_reference_replay.mm'))
out=os.environ.get('BUND_BUILD_OUTPUT_DIR',cfg['output_dir'])
target=os.path.join(out,'bund_reference_replay.mm')
report=dict(success=False,source=source,target=target,new_simulation_run=False)
p=None
def canonical(ob):
    return ob.tag,sorted(ob.attrib.items()),(ob.text or '').strip(),[canonical(c) for c in ob]
try:
    if os.path.abspath(source)==os.path.abspath(target):
        raise ValueError('Replay update requires a separate output directory')
    old_tree=ET.parse(source)
    original=old_tree.getroot().find('Objects')
    original_non_cameras=[ob for ob in original if not ob.tag.startswith('RW_camera_')]
    p=mm.Project.open(source)
    for bookmark in list(p.get_bookmarks()):
        if bookmark.get_name().startswith('RW_camera_'):
            p.remove_and_delete_object(bookmark.get_name())
    add_camera_bookmarks(mm,p,cfg['cameras'])
    p.save(target)
    p.close();p=None
    tree=ET.parse(target)
    objects=tree.getroot().find('Objects')
    for ob in original_non_cameras:
        new=objects.find(ob.tag)
        if new is None:
            raise RuntimeError('Missing original replay object '+ob.tag)
        index=list(objects).index(new)
        objects.remove(new)
        objects.insert(index,copy.deepcopy(ob))
    # Settings carry no camera references in this replay; preserve them exactly.
    settings=old_tree.getroot().find('Settings')
    settings_text=ET.tostring(settings,encoding='unicode')
    for ob in original:
        if ob.tag.startswith('RW_camera_'):
            if ob.find('GlobalID').get('v') in settings_text:
                raise RuntimeError('Replay settings refer to a removed legacy camera')
    tree.getroot().remove(tree.getroot().find('Settings'))
    tree.getroot().append(copy.deepcopy(settings))
    tree.write(target,encoding='UTF-8',xml_declaration=True)
    patch_camera_fovs(target,cfg['cameras'])
    assert all(canonical(ob)==canonical(objects.find(ob.tag)) for ob in original_non_cameras)
    ids=[ob.find('ID').get('v') for ob in objects]
    assert len(ids)==len(set(ids))
    p=mm.Project.open(target)
    cameras=sorted(b.get_name() for b in p.get_bookmarks() if b.get_name().startswith('RW_camera_'))
    assert cameras==sorted('RW_camera_'+c['name'] for c in cfg['cameras'])
    report.update(success=True,reopened=True,preserved_non_camera_objects=len(original_non_cameras),
                  camera_bookmarks=cameras,project_sha256=hashlib.sha256(open(target,'rb').read()).hexdigest())
except Exception:
    report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(out,'replay_camera_update_report.json'),'w'),indent=2)
print('REPLAY_CAMERA_UPDATE',report['success'],report.get('error',''))
