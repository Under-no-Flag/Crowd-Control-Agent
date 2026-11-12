"""Verify installed region cameras and publish dated native preview evidence."""
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box, shape

from reference_cameras import camera_axes

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/bund_reference'
ASSETS=ROOT/'doc/record/assets'
ASSETS.mkdir(parents=True,exist_ok=True)
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
cfg=load(ROOT/'config/bund_reference.json')
cameras=[c for c in cfg['cameras'] if c.get('camera_kind')=='region']
capture=load(OUT/'region_camera_checks/camera_verification.json')
reopen=load(OUT/'camera_project_verification.json')
install=load(OUT/'region_camera_install_report.json')
TASK=Path(install.get('task_directory',ROOT/'artifacts/region_camera_install/20261112'))
assert capture['success'] and reopen['success'] and install['success']
assert len(cameras)==capture['captured_camera_count']==14 and capture['bookmark_count']==len(cfg['cameras'])==23
assert all(p['camera_count']==23 for p in reopen['projects'])
codes={stage:int((TASK/(stage+'_exit_code.txt')).read_text().strip()) for stage in ['install','capture','reopen']}
assert codes['install']==codes['reopen']==0 and codes['capture'] in [0,-1073741819]

def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

assert capture['configuration_sha256']==sha(ROOT/'config/bund_reference.json')
before=load(TASK/'before/bund_reference.json')
assert cfg['cameras'][:9]==before['cameras'][:9]
assert {k:v for k,v in cfg.items() if k not in ['cameras','camera_setup_provenance']}=={k:v for k,v in before.items() if k not in ['cameras','camera_setup_provenance']}

def canonical(node):
    return node.tag,sorted(node.attrib.items()),(node.text or '').strip(),[canonical(c) for c in node]

preserved=[]
for name in ['bund_reference.mm','bund_reference_replay.mm']:
    old=ET.parse(TASK/'before'/name).getroot();new=ET.parse(OUT/name).getroot()
    a=old.find('Objects');b=new.find('Objects')
    region_tags={'RW_camera_'+c['name'] for c in cameras}
    old_regions={o.tag for o in a if o.tag in region_tags}
    assert len(b)==len(a)+14-len(old_regions)
    assert all(canonical(o)==canonical(b.find(o.tag)) for o in a if o.tag not in region_tags)
    for bookmark_tag in old_regions:
        for key in ['ID','GlobalID']:
            assert canonical(a.find(bookmark_tag+'/'+key))==canonical(b.find(bookmark_tag+'/'+key))
    assert canonical(old.find('Settings'))==canonical(new.find('Settings'))
    for camera in cfg['cameras']:
        stored=b.find('RW_camera_'+camera['name']+'/Attributes/AttrBookmarkViewpoint/Data/VerticalFov')
        assert stored is not None and abs(float(stored.get('v'))-camera['vertical_fov_deg'])<1e-6
    preserved.append(dict(project=name,existing_objects_preserved=len(a)-len(old_regions),added_bookmarks=14-len(old_regions),revised_bookmarks=len(old_regions),all_camera_fovs_verified=True,sha256=sha(OUT/name)))
old_proof=load(TASK/'before/channel_connections_verification.json')
for name in ['reference.mmdb','trajectories.csv']:
    assert sha(OUT/name)==old_proof['sha256'][str(OUT/name)]

font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
canvas=Image.new('RGB',(1440,1500),'white');draw=ImageDraw.Draw(canvas)
draw.text((15,5),f"区域相机：高于目标平台{cameras[0]['mount_height_above_surface_m']:g}米、{cameras[0]['vertical_fov_deg']:g}°；青线为目标区域投影",fill='black',font=font)
image_proof=[]
for i,c in enumerate(cameras):
    path=OUT/'region_camera_checks'/(c['name']+'_preview.png')
    with Image.open(path) as im:im.load();assert im.size==(1280,720);im=im.convert('RGB')
    image_proof.append(dict(name=c['name'],native_preview=str(path),sha256=sha(path),time_s=c['preview_time_s']))
    forward,right,up=camera_axes(c['eye'],c['target'])
    fy=360/math.tan(math.radians(c['vertical_fov_deg']/2))
    pen=ImageDraw.Draw(im)
    visible=shape(c['target_intersection_world_xz'])
    for polygon in getattr(visible,'geoms',[visible]):
        points=np.array([[x,c['target'][1],z] for x,z in polygon.exterior.coords])
        rel=points-c['eye'];depth=rel@forward
        assert np.all(depth>0)
        uv=np.stack([640+(rel@right)*fy/depth,360-(rel@up)*fy/depth],axis=1)
        assert np.all(uv>=-1e-5) and np.all(uv[:,0]<=1280+1e-5) and np.all(uv[:,1]<=720+1e-5)
        pen.line([tuple(p) for p in uv],fill=(0,220,240),width=4)
    im.save(OUT/'region_camera_checks'/(c['name']+'_target_overlay.png'))
    im.thumbnail((472,266));x=4+i%3*480;y=48+i//3*287
    canvas.paste(im,(x,y));draw.rectangle((x+2,y+2,x+326,y+31),fill='white')
    draw.text((x+7,y+4),f"{c['name']} · {c['preview_time_s']:.1f}s",fill='black',font=small)
preview_path=ASSETS/'2026-11-12_新增14个区域相机取景预览.png'
canvas.save(preview_path)

font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False})
net=load(Path(cfg['network_layout']))
fig,ax=plt.subplots(figsize=(18,6),layout='constrained')
clip=box(25,-100,235,575)
def polygons(g):
    return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def fill(g,color,alpha=.4):
    for p in polygons(g):
        points=np.asarray(p.exterior.coords);ax.fill(points[:,1],points[:,0],facecolor=color,edgecolor=color,alpha=alpha,lw=.7)
for row in net['floors']:
    fill(shape(row['polygon']).intersection(clip),'#d9dee3' if row['name']=='MainPlatform' else '#eceff1',.6)
for c in cameras:
    fill(shape(c['visible_ground_footprint_world_xz']),'#ffb444',.25)
    p=shape(c['target_polygon_world_xz']);v=np.asarray(p.exterior.coords)
    ax.plot(v[:,1],v[:,0],color='#008c9e',lw=1.4)
    e=np.array(c['eye'])[[0,2]];t=np.array(c['target'])[[0,2]]
    direction_color='#c52d36' if c.get('orientation_mode')=='cross_platform' else '#6f3eae'
    ax.annotate('',xy=(t[1],t[0]),xytext=(e[1],e[0]),arrowprops=dict(arrowstyle='->',color=direction_color,lw=2))
    ax.plot(e[1],e[0],'.',color=direction_color,ms=5)
    ax.text(t[1],t[0]+14,f"{c['region_id']:02d}",ha='center',fontsize=10,color='#005969',bbox=dict(facecolor='white',edgecolor='none',alpha=.85,pad=1))
ax.set(xlim=(-95,570),ylim=(25,230),aspect='equal',xlabel='MassMotion Z（米，左侧为北段，右侧为南段）',ylabel='MassMotion X（米）',title='14个区域相机：内陆侧横向与斜向混合（各7台）')
ax.legend(handles=[Patch(color='#008c9e',label='青色边界：目标区域'),Patch(color='#ffb444',alpha=.4,label='橙色：地面视锥'),Patch(color='#c52d36',label='红色：横向'),Patch(color='#6f3eae',label='紫色：斜向')],loc='upper left',frameon=False,ncol=4)
ax.grid(alpha=.15)
map_path=ASSETS/'2026-11-12_新增14个区域相机布局.png'
fig.savefig(map_path,dpi=160);fig.savefig(map_path.with_suffix('.svg'));plt.close(fig)

proof=dict(success=True,total_reference_cameras=23,region_camera_count=14,existing_channel_cameras_preserved=9,
           direction_groups={mode:[c['region_id'] for c in cameras if c.get('orientation_mode')==mode] for mode in ['cross_platform','oblique_platform']},
           native_exit_codes=codes,renderer_shutdown_warning=('0xC0000005 after all captures; all images decoded and both installed projects reopened independently' if codes['capture'] else None),
           simulation_rerun=False,existing_database_and_trajectories_unchanged=True,
           preserved_projects=preserved,images=image_proof,configuration_sha256=sha(ROOT/'config/bund_reference.json'),
           source_geojson_sha256=sha(ROOT/'config/sources/2026-11-12_新增相机目标区域.geojson'),
           geometric_fraction_range=[min(c['geometric_target_visible_fraction'] for c in cameras),max(c['geometric_target_visible_fraction'] for c in cameras)],
           coverage_scope='Unoccluded ground-plane frustum intersection plus native visual review; partial coverage allowed')
(OUT/'region_camera_install_verification.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
print('VERIFIED 14 region cameras, 23 total; unrelated objects and simulation unchanged')
