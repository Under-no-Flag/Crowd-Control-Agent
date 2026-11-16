"""Deterministic initial occupancy, placed inside the actual platform mesh."""
import json,random
import numpy as np
from shapely.geometry import shape,Point
def prepare(root,base,cfg):
    load=lambda p:json.loads(p.read_text(encoding='utf8'))
    geometry=load(base/'geometry/research_areas.json');layout=load(base/'geometry/behavior_layout.json')
    area=shape(geometry['areas'][0]['geometry']);v=cfg['platform_initialization'];safe=area.buffer(-v['boundary_margin_m'])
    x0,z0,x1,z1=safe.bounds;step=v['spacing_m']
    points=[(float(x),float(z)) for x in np.arange(x0,x1,step) for z in np.arange(z0,z1,step) if safe.contains(Point(x,z))]
    count=sum(cfg['population'].values());rng=random.Random(cfg['native_seed']+1907);rng.shuffle(points)
    if len(points)<count:raise ValueError('Insufficient platform capacity at registered spacing')
    xy=np.asarray(points[:count]);heights=np.full(count,np.inf)
    floor=next(r for r in layout['network']['floors'] if r['name']=='MainPlatform')
    vertices=np.asarray(floor['vertices'])
    for face in floor['faces']:
        a,b,c=vertices[face];u=b-a;w=c-a;det=u[0]*w[2]-u[2]*w[0]
        if abs(det)<1e-10:continue
        dx=xy[:,0]-a[0];dz=xy[:,1]-a[2];s=(dx*w[2]-dz*w[0])/det;t=(u[0]*dz-u[2]*dx)/det
        inside=(s>=-1e-7)&(t>=-1e-7)&(s+t<=1+1e-7)
        heights[inside]=np.minimum(heights[inside],a[1]+s[inside]*u[1]+t[inside]*w[1])
    if not np.isfinite(heights).all():raise ValueError('Initial position outside platform mesh')
    data=dict(meaning='Pre-existing platform occupants; NOT arrivals from Nanjing Road',floor='MainPlatform',
              positions=[[float(x),float(y),float(z)] for (x,z),y in zip(xy,heights)],
              background_remaining_s=[rng.randint(*v['background_remaining_s']) for _ in range(count)],
              spacing_m=step,region_area_m2=area.area,wait_style=v.get('wait_style','spread_out'))
    path=base/'geometry/platform_initial_population.json';path.write_text(json.dumps(data,indent=2),encoding='utf8')
    return str(path.relative_to(root))
