"""Export named source passage surfaces without modifying the supplied blend."""
import bpy
import hashlib
import gzip
import json
import os
from pathlib import Path

ROOT=Path(os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent'))
SOURCE=Path('E:/MassMotion/Bund_v2038_20261109/source')
OUT=ROOT/'artifacts/channel_connections_02_10/source'
OUT.mkdir(parents=True,exist_ok=True)
names=['02号_石阶','03A号_石阶','03B号_石阶','03号_转向休息平台',
       '09号_双跑石阶与休息平台','10号_连续缓坡与端部缓接']
names+=['金牛广场_抬高石铺平台']+[f'金牛广场_宽阶踏步{i:02d}' for i in range(1,7)]
source=next(SOURCE.glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(source))
names += [o.name for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('转角树池') and '石材围框' in o.name]
rows=[]
for name in names:
    obj=bpy.data.objects.get(name)
    if obj is None:raise RuntimeError('Missing source mesh '+name)
    obj.data.calc_loop_triangles()
    vertices=[]
    for vertex in obj.data.vertices:
        p=obj.matrix_world@vertex.co
        vertices.append([float(p.x),float(p.z),float(-p.y)])
    rows.append(dict(name=name,vertices=vertices,faces=[list(t.vertices) for t in obj.data.loop_triangles]))
report=dict(source_blend=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            axis='Blender X,Y,Z -> MassMotion X,Z,-Y; metres',meshes=rows)
(OUT/'passage_surfaces.json').write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8')
archive=ROOT/'config/geometry/2026-11-12_channel_passage_surfaces.json.gz'
archive.parent.mkdir(parents=True,exist_ok=True)
with gzip.open(archive,'wt',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False)
print('PASSAGE_SURFACES_EXPORTED',len(rows))
