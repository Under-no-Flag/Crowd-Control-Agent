import bpy,json,random,statistics
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'artifacts/people_scale_audit';out.mkdir(parents=True,exist_ok=True)
base=Path('E:/MassMotion/Bund_v2038_20261109')
bpy.ops.wm.open_mainfile(filepath=str(next((base/'source').glob('*.blend'))))
scene=bpy.context.scene
with bpy.data.libraries.load(str(base/'illustration/assets/people_ready.blend'),link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n.startswith('RealPerson_') and n not in ['RealPerson_02','RealPerson_09']]
models=[]
for ob in dst.objects:
    points=[v.co for v in ob.data.vertices]
    lo=[min(p[j] for p in points) for j in range(3)];hi=[max(p[j] for p in points) for j in range(3)]
    models.append(dict(name=ob.name,mesh=ob.data.name,height_m=hi[2]-lo[2],width_m=hi[0]-lo[0],depth_m=hi[1]-lo[1],foot_local_z=lo[2],object_scale=list(ob.scale)))
tracks=json.loads((root/'artifacts/bund_reference/blender/tracks.json').read_text())['tracks']
heights=[]
for aid in tracks:
    rng=random.Random(20261110+int(aid));m=rng.choice(models);scale=rng.uniform(.95,1.05);heights.append(m['height_m']*scale)
structures=[]
for ob in scene.objects:
    if ob.type=='MESH' and (ob.name.startswith('三四号_') and ('木平台' in ob.name or '江侧石铺' in ob.name)):
        verts=[ob.matrix_world@v.co for v in ob.data.vertices]
        structures.append(dict(name=ob.name,z_min=min(v.z for v in verts),z_max=max(v.z for v in verts)))
report=dict(scene_units=scene.unit_settings.system,scene_unit_scale=scene.unit_settings.scale_length,models=models,instances=len(heights),rendered_height_min_m=min(heights),rendered_height_max_m=max(heights),rendered_height_mean_m=statistics.mean(heights),foot_local_z_max_abs=max(abs(m['foot_local_z']) for m in models),structures=structures,proportion_pass=all(1.6<h<1.85 for h in heights) and all(abs(m['foot_local_z'])<.001 for m in models),note='Geometry dimensions in metre coordinates; not a biological body-proportion validation. No mesh scaling change if existing adult heights pass.')
(out/'scale_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('PROPORTION_AUDIT',report['proportion_pass'],min(heights),max(heights),flush=True)
