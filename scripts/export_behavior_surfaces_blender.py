"""Read the source scene and archive pavement needed by the visitor loop."""
import bpy,gzip,json,hashlib
from pathlib import Path
ROOT=Path(r'D:/PHDResearch/Crowd-Control-Agent')
source=next(Path('E:/MassMotion/Bund_v2038_20261109/source').glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(source))
rows=[];buildings=[]
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    if ob.visible_get() and not ob.hide_render and (ob.name.startswith('310') or '和平饭店' in ob.name or '汇中' in ob.name):
        vv=[ob.matrix_world@v.co for v in ob.data.vertices]
        if vv and max(v.z for v in vv)>5 and min(v.z for v in vv)<1:
            buildings.append(dict(name=ob.name,points=[[float(v.x),float(-v.y)] for v in vv]))
    if not (ob.name.startswith('西缘长阶_') or ('中山东一路' in ob.name and '西侧' in ob.name)
            or ob.name.startswith('北京东路_225_') or ob.name.startswith('北京东路_过街225_')
            or ob.name.startswith('北京东路_支路斑马线')
            or ob.name in ['南京东路_连续街面基板','中山东一路_含南京东路口_连续主路']):continue
    ob.data.calc_loop_triangles();vertices=[]
    for vertex in ob.data.vertices:
        p=ob.matrix_world@vertex.co;vertices.append([float(p.x),float(p.z),float(-p.y)])
    rows.append(dict(name=ob.name,vertices=vertices,faces=[list(t.vertices) for t in ob.data.loop_triangles]))
out=ROOT/'config/geometry/2026-11-12_behavior_pavements.json.gz';out.parent.mkdir(parents=True,exist_ok=True)
with gzip.open(out,'wt',encoding='utf8') as stream:
    json.dump(dict(source_blend=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),meshes=rows,active_building_footprints=buildings),stream,ensure_ascii=False)
print('BEHAVIOR_PAVEMENTS',len(rows))
