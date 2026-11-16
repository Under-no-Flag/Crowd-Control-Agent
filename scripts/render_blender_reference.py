"""Blender 4.5 background renderer, based on supplied Massmotion-cli scripts.

Uses actual native trajectories, not the illustrative placements in old scripts.
The supplied scanned people are static meshes: this renders tracked root motion,
not skeletal gait animation. Run --python ... -- --preview or --camera NAME.
"""
import bpy,json,math,random,time,sys,bisect,argparse,traceback
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

parser=argparse.ArgumentParser();parser.add_argument('--preview',action='store_true');parser.add_argument('--camera');parser.add_argument('--start-frame',type=int,default=0);parser.add_argument('--end-frame',type=int,default=500);parser.add_argument('--engine',choices=['cycles','eevee'],default='cycles');parser.add_argument('--layered',action='store_true');parser.add_argument('--data-dir',type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
root=Path(__file__).resolve().parents[1];out=root/'artifacts/bund_reference/blender'
if args.data_dir:out=args.data_dir.resolve()
base=Path('E:/MassMotion/Bund_v2038_20261109');assets=base/'illustration/assets'
data=json.loads((out/'tracks.json').read_text());tracks={int(k):v for k,v in data['tracks'].items()}
started=time.time();report=dict(success=False,phase='loading',blender=bpy.app.version_string,animation='native trajectory root motion; static scanned poses; no skeletal gait',clips=[])
def persist():
    path=out/('preview_report.json' if args.preview else ('render_'+(args.camera or 'all')+'_report.json'))
    path.write_text(json.dumps(report,indent=2),encoding='utf8')
persist()
source=next((base/'source').glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
# The original source contains no display crowd. Keep original environment.
for ob in list(bpy.data.objects):
    if ob.name.startswith(('Pedestrian_','DisplayPerson_','Track_','Cordon_')):bpy.data.objects.remove(ob,do_unlink=True)
with bpy.data.libraries.load(str(assets/'people_ready.blend'),link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n.startswith('RealPerson_') and n not in ['RealPerson_02','RealPerson_09']]
templates=[o for o in dst.objects if o]
report['templates']=[dict(name=o.name,faces=len(o.data.polygons),rigged=bool(o.find_armature())) for o in templates]
# Resolve texture paths before packing the deliverable scene.
missing=[]
for im in bpy.data.images:
    if im.source!='FILE' or im.packed_file:continue
    path=Path(bpy.path.abspath(im.filepath))
    if not path.exists():
        alternative=assets/'extracted'/Path(im.filepath).name
        if alternative.exists():im.filepath=str(alternative);im.reload()
        else:missing.append(dict(image=im.name,path=im.filepath))
report['missing_textures']=missing
if missing:raise RuntimeError('Missing texture files: '+str(missing))
meshes=[o.data for o in templates]
# All models have their feet normalized to local Z=0 by fix_jfh_people_blender.py.
for ob in templates:bpy.data.objects.remove(ob,do_unlink=True)
crowd=bpy.data.collections.new('Reference trajectory people');scene.collection.children.link(crowd)
objects={};modelmap={}
for aid in tracks:
    rng=random.Random(20261110+aid);mesh=rng.choice(meshes)
    ob=bpy.data.objects.new('ReferencePerson_%05d'%aid,mesh);crowd.objects.link(ob)
    # Stable appearance and height in every camera.
    scale=rng.uniform(.95,1.05);ob.scale=(scale,)*3;objects[aid]=ob
    modelmap[aid]=dict(mesh=mesh.name,height_scale=scale)

def mm_to_blender(p):return Vector((p[0],-p[2],p[1]))
cams={}
for c in data['cameras']:
    cam=bpy.data.objects.new('ReferenceCamera_'+c['name'],bpy.data.cameras.new('ReferenceCamera_'+c['name']));scene.collection.objects.link(cam)
    cam.location=mm_to_blender(c['eye']);target=mm_to_blender(c['target'])
    forward=(target-cam.location).normalized();right=forward.cross(mm_to_blender(c.get('up',[0,1,0]))).normalized();up=right.cross(forward)
    cam.rotation_euler=Matrix((right,up,-forward)).transposed().to_euler()
    cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
    cam.data.lens=12/math.tan(math.radians(c.get('vertical_fov_deg',30.0)/2));cam.data.clip_start=.05;cam.data.clip_end=12000
    cams[c['name']]=cam
if args.engine=='cycles':
    scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True
    prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
    for device in prefs.devices:device.use=device.type=='OPTIX'
    scene.cycles.device='GPU'
else:
    scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=16
scene.render.resolution_x,scene.render.resolution_y=data.get('resolution',[1280,720]);scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.compression=15
scene.render.fps=data.get('fps',25);scene.render.film_transparent=False;scene.render.use_persistent_data=True
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
# Draw every tracked person at the corresponding instant; geometry occludes them.
lastheading={};timearrays={aid:[r[0] for r in tr] for aid,tr in tracks.items()}
max_interpolation_error=0
def update(t):
    active=0
    for aid,tr in tracks.items():
        ob=objects[aid]
        if t<tr[0][0]-1e-7 or t>tr[-1][0]+1e-7:
            if not ob.hide_render:ob.hide_render=True
            continue
        i=max(0,min(len(tr)-1,bisect.bisect_right(timearrays[aid],t)-1));a=tr[i];b=tr[min(i+1,len(tr)-1)]
        f=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 0
        p=[a[j]+f*(b[j]-a[j]) for j in range(1,4)]
        # Camera-frustum culling avoids updating distant, invisible avatars.
        world=mm_to_blender(p)
        screen=world_to_camera_view(scene,scene.camera,world+Vector((0,0,.9)))
        if screen.z<=0 or not (-.04<screen.x<1.04 and -.08<screen.y<1.08):
            if not ob.hide_render:ob.hide_render=True
            continue
        vx=a[4]+f*(b[4]-a[4]);vz=a[6]+f*(b[6]-a[6])
        # Scanned templates face local -Y. Blender horizontal velocity is
        # (vx,-vz), so rotation about +Z is atan2(vx,vz).
        if math.hypot(vx,vz)>.08:lastheading[aid]=math.atan2(vx,vz)
        ob.rotation_euler[2]=lastheading.get(aid,0)
        # Native continuous stair surfaces remain authoritative for trajectories.
        ob.location=world;ob.location.z+=.015
        if ob.hide_render:ob.hide_render=False
        active+=1
    bpy.context.view_layer.update();return active

report.update(phase='ready',source_scene=str(source),people_asset=str(assets/'people_ready.blend'),agents=len(objects),coordinate_transform=data['coordinate_transform'],fps=scene.render.fps,resolution=data.get('resolution',[1280,720]),model_assignment=modelmap,engine=args.engine,layered=args.layered,orientation='template forward -Y; atan2(vx,vz)')
persist()
selected=[c for c in data['cameras'] if not args.camera or c['name']==args.camera]
environment=[(ob,ob.hide_render) for ob in scene.objects if not ob.name.startswith('ReferencePerson_') and ob.type not in ['CAMERA','LIGHT']]
for c in selected:
    scene.camera=cams[c['name']];bpy.context.view_layer.update();update(c['start'])
    if args.layered:
        for ob,hidden in environment:ob.hide_render=hidden
        for ob in objects.values():ob.hide_render=True
        scene.use_nodes=False;scene.render.film_transparent=False;scene.view_layers[0].use_pass_z=True
        scene.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
        background=out/(c['name']+'_environment.exr');scene.render.filepath=str(background)
        bpy.ops.render.render(write_still=True)
        bg=bpy.data.images.load(str(background),check_existing=False)
        for ob,hidden in environment:ob.hide_render=True
        scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_depth='8'
        scene.use_nodes=True;nodes=scene.node_tree.nodes;nodes.clear();links=scene.node_tree.links
        fg=nodes.new('CompositorNodeRLayers');static=nodes.new('CompositorNodeImage');static.image=bg
        print('BACKGROUND_PASSES',list(static.outputs.keys()),flush=True)
        front=nodes.new('CompositorNodeMath');front.operation='LESS_THAN'
        links.new(fg.outputs['Depth'],front.inputs[0]);links.new(static.outputs['Depth'],front.inputs[1])
        alpha=nodes.new('CompositorNodeMath');alpha.operation='MULTIPLY'
        links.new(front.outputs[0],alpha.inputs[0]);links.new(fg.outputs['Alpha'],alpha.inputs[1])
        masked=nodes.new('CompositorNodeSetAlpha');links.new(fg.outputs['Image'],masked.inputs['Image']);links.new(alpha.outputs[0],masked.inputs['Alpha'])
        over=nodes.new('CompositorNodeAlphaOver');links.new(static.outputs['Combined'],over.inputs[1]);links.new(masked.outputs['Image'],over.inputs[2])
        output=nodes.new('CompositorNodeComposite');links.new(over.outputs[0],output.inputs[0])
        update(c['start'])
    if args.preview:
        scene.render.filepath=str(out/(c['name']+'_preview.png'));st=time.time();bpy.ops.render.render(write_still=True)
        report['clips'].append(dict(camera=c,preview=scene.render.filepath,render_seconds=time.time()-st));persist()
        continue
    frames=out/('layered' if args.layered else '.')/c['name'];frames.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    scene['trajectory_file']=str(out/'tracks.json');scene['animation_note']=report['animation']
    # Save the editable scene once; trajectories are replayed by this script.
    if not (out/'reference_real_people.blend').exists():
        bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'reference_real_people.blend'))
    st=time.time()
    # One animation operation retains Eevee's static scene cache across frames.
    # Repeated write_still operations rebuild that cache for every image.
    scene.frame_start=args.start_frame;scene.frame_end=args.end_frame-1
    scene.render.filepath=str(frames/'#####')
    def on_frame(sc,*unused):
        frame=sc.frame_current;t=c['start']+frame/scene.render.fps;active=update(t)
        if frame%10==0:
            report.update(phase='rendering',current_camera=c['name'],frame=frame,simulation_time_s=t,active=active,elapsed_seconds=time.time()-started);persist()
    bpy.app.handlers.frame_change_pre.append(on_frame)
    try:bpy.ops.render.render(animation=True)
    finally:bpy.app.handlers.frame_change_pre.remove(on_frame)
    report['clips'].append(dict(camera=c,frames=args.end_frame-args.start_frame,render_seconds=time.time()-st));persist()
report.update(success=True,phase='complete',elapsed_seconds=time.time()-started);persist()
print('BLENDER_REFERENCE_COMPLETE',report['elapsed_seconds'],flush=True)
