"""Run with MassMotionConsole --scriptfile; creates a separate runnable scene."""
import os, sys, json, traceback, xml.etree.ElementTree as ET, copy
import massmotion_11_0 as mm
ROOT = os.environ.get('BUND_REPO', r'D:\PHDResearch\Crowd-Control-Agent')
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from reference_camera_sdk import add_camera_bookmarks,patch_camera_fovs
from reference_network_sdk import apply_network,preserve_source_objects,patch_connector_goals
cfg = json.load(open(os.path.join(ROOT,'config','bund_reference.json')))
out = os.environ.get('BUND_BUILD_OUTPUT_DIR',cfg['output_dir']); os.makedirs(out, exist_ok=True)
report = {'success':False}; p = None
try:
    p = mm.Project.open(cfg['source_project'])
    network=json.load(open(cfg['network_layout'],encoding='utf-8'))
    apply_network(mm,p,network)
    p.set_working_directory(cfg['output_dir']); p.set_start_time_in_seconds(0)
    p.set_duration_in_seconds(cfg['duration']); p.set_frame_rate(cfg['frame_rate']); p.set_random_seed(cfg['seed'])
    profile = p.create_profile('RW_AdultWalkers')
    profile.set_speed_distribution(mm.Distribution.create_normal(.7,1.9,1.3,.2))
    for name,r in cfg['portals'].items():
        x,y,z = r['position']; w = r['half_width']
        ob = p.create_portal(name,mm.MeshGeometry.create_flat_polygon(y,[mm.Vec2d(x-w,z-w),mm.Vec2d(x+w,z-w),mm.Vec2d(x+w,z+w),mm.Vec2d(x-w,z+w)]))
        ob.set_visible(False)
    for r in cfg['routes']:
        j = p.create_journey(r['name']); j.set_profile(profile.get_id())
        j.set_origins([p.get_portal(r['origin']).get_id()]); j.set_assigned_destinations([p.get_portal(r['destination']).get_id()])
        j.set_population_evenly_over_interval(r['start'],r['arrival_duration'],r['count'])
    add_camera_bookmarks(mm,p,cfg['cameras'])
    target = os.path.join(out,'bund_reference.mm'); p.save(target); p.close(); p=None
    # Retain original geometry and explicit stair goal endpoints byte-for-byte
    # at the XML object level: the SDK otherwise regenerates these on saving.
    kept=preserve_source_objects(cfg['source_project'],target,network['revision']['modified_original_objects'])
    patch_connector_goals(target,network)
    patch_camera_fovs(target,cfg['cameras'])
    p=mm.Project.open(target)
    report.update(success=True,project=target,floors=len(p.get_floors()),stairs=len(p.get_stairs()),ramps=len(p.get_ramps()),journeys=len(p.get_journeys()),population=sum(r['count'] for r in cfg['routes']),cameras=cfg['cameras'],source_objects_preserved=kept,network_revision=cfg['network_revision'])
except Exception:
    report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(out,'build_report.json'),'w'),indent=2)
print('REFERENCE_BUILD',report)
