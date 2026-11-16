"""Compare matched native initialization runs, retaining raw peak counters."""
import csv,json,xml.etree.ElementTree as ET
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'artifacts/behavior_memory'
a=json.loads((out/'dense/memory_report.json').read_text());b=json.loads((out/'sparse/memory_report.json').read_text())
assert a['success'] and b['success'],'Both native initializations must pass'
layout=json.loads((out/'sparse/layout.json').read_text(encoding='utf8'));dense=ET.parse(out/'dense/bund_behavior.mm').getroot().find('Objects');sparse=ET.parse(out/'sparse/bund_behavior.mm').getroot().find('Objects')
for row in layout['network']['floors']+layout['network']['connections']:
    name=row['name'];assert ET.tostring(dense.find(name+'/Body/Geometry'))==ET.tostring(sparse.find(name+'/Body/Geometry')),name
for row in layout['network']['floors']:
    for objects in [dense,sparse]:assert objects.find(row['name']+'/Attributes/AttrSurfaceMapResolution/Data/EnumString').get('v')=='SurfaceMapResolution20cm'
for name in layout['portals']:assert ET.tostring(dense.find(name+'/Body'))==ET.tostring(sparse.find(name+'/Body')),name
report=dict(success=True,comparison='same native geometry, retained goals, 20cm navigation grid, 8 threads, no births; node count only',node_reduction=layout['node_reduction'],dense=a,sparse=b,working_set_reduction_fraction=1-b['peak_working_set_bytes']/a['peak_working_set_bytes'],private_memory_reduction_fraction=1-b['peak_private_bytes']/a['peak_private_bytes'],initialization_speedup=a['native']['initialization_seconds']/b['native']['initialization_seconds'],previous_10cm_observation=dict(working_set_bytes=31190200320,status='single observed value during interrupted initialization; not a completed peak measurement'))
(out/'comparison.json').write_text(json.dumps(report,indent=2),encoding='utf8')
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,'svg.fonttype':'none'})
fig,ax=plt.subplots(figsize=(9,4.5))
for variant,label,color in [('dense','175个中间节点（214目标）','#bf6472'),('sparse','18个中间节点（57目标）','#178c95')]:
    with (out/variant/'memory_samples.csv').open(newline='') as stream:rows=list(csv.DictReader(stream))
    ax.plot([float(r['elapsed_s']) for r in rows],[int(r['working_set_bytes'])/2**30 for r in rows],label=label,color=color,lw=2)
ax.set_xlabel('原生进程运行时间（秒）');ax.set_ylabel('进程工作集（GiB）');ax.set_title('中间节点精简前后内存实测：20cm网格、8线程、无出生客流');ax.legend();ax.grid(alpha=.2);fig.tight_layout()
assets=ROOT/'doc/record/assets';assets.mkdir(parents=True,exist_ok=True)
for ext in ['png','svg']:fig.savefig(assets/('2026-11-12_中间节点缩减与内存对比.'+ext),dpi=180)
print(json.dumps({k:report[k] for k in ['working_set_reduction_fraction','private_memory_reduction_fraction','initialization_speedup']},indent=2))
