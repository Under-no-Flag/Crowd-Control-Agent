"""Build a render-visible static BVH and export camera-masked histories; Blender CLI."""
import argparse
import json
import sys
import time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from paper_b_observations import project,publish,history_rows,history_signature,self_check,sha

parser=argparse.ArgumentParser();parser.add_argument('--experiment',required=True,type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);base=args.experiment.resolve()
out=base/'visibility';out.mkdir(exist_ok=True)
source=next(Path('E:/MassMotion/Bund_v2038_20261109/source').glob('*.blend'))
started=time.time();bpy.ops.wm.open_mainfile(filepath=str(source))
cameras=json.loads((ROOT/'config/bund_reference.json').read_text(encoding='utf8'))['cameras']
checks=self_check(cameras);vertices=[];faces=[];objects=[];excluded=[]
depsgraph=bpy.context.evaluated_depsgraph_get()
for obj in bpy.context.scene.objects:
    if obj.type!='MESH':continue
    # Exclude hidden legacy whiteboxes, as in the visible scene used for the reference.
    if obj.hide_render or not obj.visible_get():excluded.append(obj.name);continue
    evaluated=obj.evaluated_get(depsgraph);mesh=evaluated.to_mesh();offset=len(vertices)
    vertices.extend([evaluated.matrix_world@v.co for v in mesh.vertices])
    faces.extend([tuple(offset+i for i in face.vertices) for face in mesh.polygons])
    objects.append(dict(name=obj.name,vertices=len(mesh.vertices),faces=len(mesh.polygons)))
    evaluated.to_mesh_clear()
bvh=BVHTree.FromPolygons(vertices,faces,all_triangles=False,epsilon=0.0001)

def world(p):return Vector((float(p[0]),-float(p[2]),float(p[1])))

# Independent Blender camera projection checks for the recorded eye/target/up/FOV.
projection_crosschecks=[]
for camera in cameras:
    cam=bpy.data.objects.new('ProtocolAuditCamera',bpy.data.cameras.new('ProtocolAuditCamera'))
    bpy.context.scene.collection.objects.link(cam);cam.location=world(camera['eye'])
    forward=(world(camera['target'])-cam.location).normalized();right=forward.cross(world(camera['up'])).normalized();up=right.cross(forward)
    cam.rotation_euler=Matrix((right,up,-forward)).transposed().to_euler();cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
    cam.data.lens=12/np.tan(np.deg2rad(camera['vertical_fov_deg']/2))
    scene=bpy.context.scene;scene.render.resolution_x,scene.render.resolution_y=camera['resolution'];scene.render.resolution_percentage=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1;bpy.context.view_layer.update()
    test_points=[world(camera['target']),world(camera['target'])+right*2+up*1]
    native_points=[[v.x,v.z,-v.y] for v in test_points];pixels,_=project(camera,native_points)
    errors=[]
    for point,pixel in zip(test_points,pixels):
        q=world_to_camera_view(scene,cam,point);w,h=camera['resolution'];errors.append(float(np.linalg.norm(pixel-np.array([q.x*w,(1-q.y)*h]))))
    projection_crosschecks.append(dict(camera_id=camera['name'],max_error_px=max(errors)))
    bpy.data.objects.remove(cam,do_unlink=True)
assert max(r['max_error_px'] for r in projection_crosschecks)<.05

def visible(camera,points):
    # Static geometry and camera: identical coordinates have identical visibility.
    # Exact deduplication (no rounding) avoids recasting stationary people each second.
    points,inverse=np.unique(points,axis=0,return_inverse=True)
    result=np.zeros(len(points),dtype=bool);eye=world(camera['eye'])
    for height in [1.0,1.65]:
        raised=points+np.array([0.,height,0.]);_,inside=project(camera,raised)
        for i in np.flatnonzero(inside & ~result):
            end=world(raised[i]);delta=end-eye;distance=delta.length
            hit=bvh.ray_cast(eye,delta.normalized(),max(0.,distance-.02))
            if hit[0] is None:result[i]=True
    return result[inverse]

report=dict(status='running',observation_model='static_occlusion',body_points_m=[1.0,1.65],
            body_rule='head OR torso inside image and unobstructed',ray_endpoint_tolerance_m=.02,
            clip_m=[.05,12000],scene=str(source),scene_sha256=sha(source),camera_sha256=sha(ROOT/'config/bund_reference.json'),
            code_sha256={n:sha(ROOT/'scripts'/n) for n in ['paper_b_observations.py','paper_b_visibility_blender.py']},
            mesh_objects=objects,excluded_objects=excluded,projection_checks=checks,blender_projection_crosschecks=projection_crosschecks,
            material_rule='Included static meshes are opaque; transparency/alpha textures and pedestrian occlusion are not modeled',branches=[])
samples_path=base/'geometry/coverage_samples.json'
if samples_path.exists():
    samples=json.loads(samples_path.read_text(encoding='utf8'));positions=np.asarray([s['p'] for s in samples['points']])
    counts=np.zeros(len(positions),dtype=int);frustum_counts=np.zeros(len(positions),dtype=int)
    for camera in cameras:
        counts+=visible(camera,positions)
        frustum=np.zeros(len(positions),dtype=bool)
        for height in [1.,1.65]:frustum|=project(camera,positions+np.array([0.,height,0.]))[1]
        frustum_counts+=frustum
    for s,count,frustum_count in zip(samples['points'],counts,frustum_counts):s.update(visible_camera_count=int(count),frustum_camera_count=int(frustum_count))
    (out/'coverage.json').write_text(json.dumps(samples,separators=(',',':')),encoding='utf8')
    report['coverage']=dict(sample_points=len(positions),visible_points=int((counts>0).sum()),frustum_points=int((frustum_counts>0).sum()),missing_surface_issues=samples['issues'],interpretation='2m sampled floor geometry; not continuous coverage nor connection coverage')
manifest=json.loads((base/'manifest.json').read_text(encoding='utf8'))
cached_key=None;cached_bundle=None;cached_source=None
for path in manifest['branches']:
    spec=json.loads(Path(path).read_text(encoding='utf8'));branch=Path(spec['output_dir'])
    if not (branch/'process_report.json').exists():continue
    run=json.loads((branch/'run_report.json').read_text(encoding='utf8'))
    if not run.get('success'):continue
    rows=history_rows(branch/'trajectories.csv',spec['t0_s'],spec['history_s'])
    key=history_signature(rows,spec['t0_s'],spec['history_s']);reused=None
    if key==cached_key:
        bundle=cached_bundle;reused=cached_source
    else:
        bundle=publish(cameras,rows,spec['t0_s'],spec['history_s'],visible)
        cached_key=key;cached_bundle=bundle;cached_source=str(branch)
    bundle.update(camera_configuration_sha256=report['camera_sha256'],static_scene_sha256=report['scene_sha256'])
    target=branch/'observation_bundle.json';target.write_text(json.dumps(bundle,separators=(',',':')),encoding='utf8')
    report['branches'].append(dict(path=str(branch),raw_private_samples=len(rows),published_samples=len(bundle['records']),observation_sha256=sha(target),source_history_sha256=key,identical_history_reused_from=reused))
    print('OBSERVATIONS',str(branch),len(bundle['records']),flush=True)

# Independent ray tests with a synthetic opaque wall and the same coordinate transform.
wall=BVHTree.FromPolygons([Vector((-1,0,0)),Vector((1,0,0)),Vector((1,0,2)),Vector((-1,0,2))],[(0,1,2,3)])
blocked=wall.ray_cast(Vector((0,-1,1)),Vector((0,1,0)),2)[0] is not None
clear=wall.ray_cast(Vector((2,-1,1)),Vector((0,1,0)),2)[0] is None
assert blocked and clear
report.update(status='complete',synthetic_wall_check=dict(blocked=blocked,clear=clear),elapsed_s=time.time()-started)
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('VISIBILITY_COMPLETE',len(report['branches']),flush=True)
