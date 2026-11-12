"""Record the exact Blender camera convention and test K[R|t] projection."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1];out=root/'artifacts/camera_calibration';out.mkdir(parents=True,exist_ok=True)
cfg=json.loads((root/'config/closeup_cameras.json').read_text())
data=json.loads((root/'artifacts/bund_reference/blender_closeup_4k/tracks.json').read_text())
run=json.loads((root/'artifacts/bund_reference/blender_closeup_4k/render_all_report.json').read_text())
assert run['success'] and cfg['cameras']==data['cameras']
assert [r['camera'] for r in run['clips']]==cfg['cameras']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
w,h=cfg['resolution'];scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
B=Matrix(((1,0,0),(0,0,-1),(0,1,0)));C=Matrix(((1,0,0),(0,-1,0),(0,0,-1)))
rows=[]
for c in cfg['cameras']:
    cam=bpy.data.objects.new(c['name'],bpy.data.cameras.new(c['name']));scene.collection.objects.link(cam)
    cam.location=B@Vector(c['eye']);target=B@Vector(c['target']);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.lens=12/math.tan(math.radians(15));cam.data.clip_start=.05;cam.data.clip_end=12000
    scene.camera=cam;bpy.context.view_layer.update()
    P=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h,scale_x=1,scale_y=1)
    K=Matrix(((w*.5*P[0][0],0,w*.5),(0,h*.5*P[1][1],h*.5),(0,0,1)))
    R=C@cam.matrix_world.to_3x3().transposed()@B;t=-(R@Vector(c['eye']))
    direction=(Vector(c['target'])-Vector(c['eye'])).normalized();up=B.transposed()@(cam.matrix_world.to_3x3()@Vector((0,1,0)))
    tests=[]
    for d in [(0,0,0),(2,0,0),(-2,0,0),(0,1,0),(0,0,2),(0,-1,-2)]:
        pt=Vector(c['target'])+Vector(d);uv=world_to_camera_view(scene,cam,B@pt);pixel=Vector((uv.x*w,(1-uv.y)*h))
        q=K@(R@pt+t);estimated=Vector((q.x/q.z,q.y/q.z));tests.append((pixel-estimated).length)
    assert max(tests)<.02,tests
    rows.append(dict(camera_id=c['name'],position_world_mm_m=c['eye'],look_at_world_mm_m=c['target'],up_world_mm=list(up),forward_world_mm=list(direction),yaw_from_positive_z_deg=math.degrees(math.atan2(direction.x,direction.z)),pitch_from_horizontal_deg=math.degrees(math.asin(direction.y)),roll_about_view_deg=0,blender_camera_to_world=[list(r) for r in cam.matrix_world],blender_quaternion_wxyz=list(cam.rotation_euler.to_quaternion()),world_mm_to_opencv_R=[list(r) for r in R],world_mm_to_opencv_t_m=list(t),K_pixels=[list(r) for r in K],image_size=[w,h],vertical_fov_deg=30,distortion=[0,0,0,0,0],clip_video_start_simulation_s=c['start'],frame_period_s=1/cfg['fps'],frames=100,last_observed_simulation_s=c['start']+99/cfg['fps'],projection_check_max_error_px=max(tests)))
record=dict(version=1,world='MassMotion local metres; X/Z horizontal, +Y up',blender_world='(X,Y,Z)=(mm_x,-mm_z,mm_y)',camera='OpenCV: +X image right, +Y image down, +Z forward; homogeneous pixel s*[u,v,1]=K*(R*world_mm+t)',pixel_origin='top-left; continuous pixel-edge convention; validate detector coordinate convention before pixel-centre adjustments',provenance='Reconstructed with the exact rendering camera code and cross-checked against completed render report; no video-image calibration estimate',cameras=rows,all_projection_checks_passed=True,has_common_observation_time=False,synchronization_note='Current intervals 60..79.8,70..89.8,80..99.8 s have no common time for all three cameras. Do not merge them as a synchronous snapshot.')
path=root/'config/camera_calibration_4k.json';path.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
(out/'verification.json').write_text(json.dumps(dict(success=True,max_projection_error_px=max(r['projection_check_max_error_px'] for r in rows),calibration_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),blender_version=bpy.app.version_string),indent=2))
print('CAMERA_CALIBRATION_VERIFIED',record['cameras'][0]['K_pixels'],flush=True)
