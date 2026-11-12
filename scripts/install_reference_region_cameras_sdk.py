"""Install or revise regional viewpoints, preserving unrelated objects and IDs."""
import copy
import json
import os
import sys
import traceback
import xml.etree.ElementTree as ET

import massmotion_11_0 as mm

ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
sys.path.insert(0,os.path.join(ROOT,'scripts'))
from reference_camera_sdk import add_camera_bookmarks,camera_viewpoint,patch_camera_fovs

cfg=json.load(open(os.path.join(ROOT,'config/bund_reference.json')))
out=os.environ['BUND_REGION_CANDIDATE_DIR']
os.makedirs(out,exist_ok=True)
regions=[c for c in cfg['cameras'] if c.get('camera_kind')=='region']
report=dict(success=False,new_simulation_run=False,task_directory=os.path.dirname(out),projects=[])
shared_cameras=None
p=None

def canonical(node):
    return node.tag,sorted(node.attrib.items()),(node.text or '').strip(),[canonical(c) for c in node]

try:
    # Create the shared bookmark IDs after the replay run's IDs, then reuse
    # exactly these objects in the base project so base and replay stay paired.
    for filename in ['bund_reference_replay.mm','bund_reference.mm']:
        source=os.path.join(cfg['output_dir'],filename)
        target=os.path.join(out,filename)
        if os.path.abspath(source)==os.path.abspath(target):raise ValueError('Use a separate candidate directory')
        original_tree=ET.parse(source)
        original=original_tree.getroot().find('Objects')
        region_names={'RW_camera_'+c['name'] for c in regions}
        present={n for n in region_names if original.find(n) is not None}
        if present and present!=region_names:raise ValueError('Only part of the region camera set exists')
        p=mm.Project.open(source)
        if present:
            bookmarks={b.get_name():b for b in p.get_bookmarks()}
            for camera in regions:
                bookmark=bookmarks['RW_camera_'+camera['name']]
                bookmark.set_apply_viewpoint(True);bookmark.set_viewpoint(camera_viewpoint(mm,camera))
        else:add_camera_bookmarks(mm,p,regions)
        p.save(target);p.close();p=None
        tree=ET.parse(target);objects=tree.getroot().find('Objects')
        for old in original:
            if old.tag in region_names:continue
            new=objects.find(old.tag)
            if new is None:raise RuntimeError('Missing existing object '+old.tag)
            index=list(objects).index(new);objects.remove(new);objects.insert(index,copy.deepcopy(old))
        if shared_cameras is None:
            shared_cameras=[copy.deepcopy(objects.find('RW_camera_'+c['name'])) for c in regions]
        else:
            for camera in shared_cameras:
                new=objects.find(camera.tag);index=list(objects).index(new)
                objects.remove(new);objects.insert(index,copy.deepcopy(camera))
        tree.getroot().remove(tree.getroot().find('Settings'))
        tree.getroot().append(copy.deepcopy(original_tree.getroot().find('Settings')))
        ids=[ob.find('ID').get('v') for ob in objects]
        gids=[ob.find('GlobalID').get('v') for ob in objects]
        assert len(set(ids))==len(ids) and len(set(gids))==len(gids)
        assert all(canonical(ob)==canonical(objects.find(ob.tag)) for ob in original if ob.tag not in region_names)
        for name in present:
            for key in ['ID','GlobalID']:
                assert canonical(original.find(name+'/'+key))==canonical(objects.find(name+'/'+key))
        tree.write(target,encoding='UTF-8',xml_declaration=True)
        patch_camera_fovs(target,cfg['cameras'])
        p=mm.Project.open(target)
        actual={b.get_name() for b in p.get_bookmarks() if b.get_name().startswith('RW_camera_')}
        assert actual=={'RW_camera_'+c['name'] for c in cfg['cameras']}
        report['projects'].append(dict(source=source,target=target,existing_objects_preserved=len(original)-len(present),
                                       existing_settings_preserved=True,added_region_cameras=len(regions)-len(present),
                                       revised_region_cameras=len(present),camera_count=len(actual),reopened=True))
        p.close();p=None
    report['success']=True
except Exception:
    report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(out,'region_camera_install_report.json'),'w'),indent=2)
print('REGION_CAMERAS_INSTALLED',report['success'],report.get('error',''))
