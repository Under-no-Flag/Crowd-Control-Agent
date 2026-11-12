"""Add source-backed bidirectional passages to a derived calculation network."""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, MultiPoint, Point, Polygon, mapping, shape
from shapely.ops import nearest_points, substring, unary_union

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path('E:/MassMotion/Bund_v2038_20261109')


def polygon_parts(g):
    if g.geom_type=='Polygon':return [g]
    return [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']


def triangulate(g):
    for polygon in polygon_parts(g):
        if polygon.area>1e-5:
            yield from shapely.constrained_delaunay_triangles(polygon).geoms


def source_top(row, only_top_level=False):
    vertices=np.asarray(row['vertices']);tt=vertices[np.asarray(row['faces'])]
    normal=np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0])
    # Reject vertical risers, including near-vertical triangles with roundoff.
    tt=tt[normal[:,1]/np.maximum(np.linalg.norm(normal,axis=1),1e-15)>.3]
    if only_top_level:
        tt=tt[np.max(np.abs(tt[:,:,1]-tt[:,:,1].max()),axis=1)<.003]
    return tt


def footprint(tt):
    return unary_union([Polygon(t[:,[0,2]]) for t in tt]).buffer(0)


class HeightField:
    def __init__(self, triangles):
        self.t=np.asarray(triangles,dtype=float)
        self.a=self.t[:,0];self.e1=self.t[:,1]-self.a;self.e2=self.t[:,2]-self.a
        self.det=self.e1[:,0]*self.e2[:,2]-self.e1[:,2]*self.e2[:,0]
        keep=np.abs(self.det)>1e-10
        self.a,self.e1,self.e2,self.det=[a[keep] for a in [self.a,self.e1,self.e2,self.det]]
    def __call__(self,x,z):
        dx=x-self.a[:,0];dz=z-self.a[:,2]
        u=(dx*self.e2[:,2]-dz*self.e2[:,0])/self.det
        v=(self.e1[:,0]*dz-self.e1[:,2]*dx)/self.det
        mask=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        if not mask.any():raise ValueError(f'Point outside source height field: {x},{z}')
        return float(np.max((self.a[:,1]+u*self.e1[:,1]+v*self.e2[:,1])[mask]))


def mesh(name,g,height,kind='floor'):
    vertices=[];faces=[]
    for triangle in triangulate(g):
        points=[[float(x),float(height(x,z) if callable(height) else height),float(z)]
                for x,z in list(triangle.exterior.coords)[:3]]
        if np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]))[1]<0:
            points[1],points[2]=points[2],points[1]
        off=len(vertices);vertices.extend(points);faces.append([off,off+1,off+2])
    return dict(name=name,kind=kind,vertices=vertices,faces=faces,polygon=mapping(g),area=float(g.area))


def clipped_floor(row,cut):
    """Clip each original triangle, preserving its actual local height plane."""
    vv=np.asarray(row['vertices']);vertices=[];faces=[]
    for indices in row['faces']:
        t=vv[indices];polygon=Polygon(t[:,[0,2]])
        if polygon.area<1e-10:continue
        remaining=polygon.difference(cut)
        if remaining.is_empty:continue
        coeff=np.linalg.solve(np.c_[t[:,0],t[:,2],np.ones(3)],t[:,1])
        for tri in triangulate(remaining):
            pts=[[float(x),float(coeff@[x,z,1]),float(z)] for x,z in list(tri.exterior.coords)[:3]]
            if np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0]))[1]<0:pts[1],pts[2]=pts[2],pts[1]
            off=len(vertices);vertices.extend(pts);faces.append([off,off+1,off+2])
    g=shape(row['polygon']).difference(cut).buffer(0)
    return dict(name=row['name'],kind='floor',vertices=vertices,faces=faces,polygon=mapping(g),area=float(g.area))


def line_parts(g):
    if g.geom_type=='LineString':return [g]
    return [p for p in getattr(g,'geoms',[]) if p.geom_type=='LineString']


def goal_line(floor_polygon,source_point,side,max_half,height):
    candidates=[]
    for inset in [.65,1.,1.5,2.,3.]:
        safe=floor_polygon.buffer(-inset)
        if safe.is_empty:continue
        q=nearest_points(safe,Point(source_point))[0]
        center=np.array([q.x,q.y])
        cut=floor_polygon.buffer(-.25).intersection(LineString([center-side*60,center+side*60]))
        lines=line_parts(cut)
        if not lines:continue
        line=min(lines,key=lambda p:p.distance(q))
        d=line.project(q);half=min(max_half,d-.04,line.length-d-.04)
        candidates.append((half,-q.distance(Point(source_point)),line,d))
    if not candidates:raise ValueError('No safe landing cross-section')
    half,_,line,d=max(candidates,key=lambda v:(v[0],v[1]))
    if half<.6:raise ValueError(f'Landing width is too small: {half*2:.3f}m')
    segment=substring(line,d-half,d+half)
    return [[float(x),float(height(x,z)),float(z)] for x,z in [segment.coords[0],segment.coords[-1]]]


def prepare_network(root=ROOT):
    archive=root/'config/geometry/2026-11-12_channel_passage_surfaces.json.gz'
    if not archive.exists():
        raise FileNotFoundError('Run export_channel_connections_blender.py in Blender before preparing this network')
    with gzip.open(archive,'rt',encoding='utf-8') as stream:raw=json.load(stream)
    source_rows={r['name']:r for r in raw['meshes']}
    net=json.loads((SOURCE/'config/network_layout.json').read_text(encoding='utf-8'))
    original_floors={r['name']:r for r in net['floors']}
    floor_g={name:shape(row['polygon']) for name,row in original_floors.items()}
    fields={name:HeightField(np.asarray(row['vertices'])[row['faces']]) for name,row in original_floors.items()}
    obstacles=json.loads((SOURCE/'source/obstacle_footprints.json').read_text(encoding='utf-8'))
    plants=unary_union([MultiPoint(r['points']).convex_hull for r in obstacles if not r['building']]).buffer(.02)
    local_planters=[MultiPoint(np.array(r['vertices'])[:,[0,2]]).convex_hull
                    for r in raw['meshes'] if r['name'].startswith('转角树池') and '石材围框' in r['name']]
    if local_planters:plants=plants.union(unary_union(local_planters).buffer(.02))
    specs=[('Stair02','02号_石阶','LowerPromenade','MainPlatform',.13,3.108,2),
           ('Stair03A','03A号_石阶','LowerPromenade','Landing03',.13,1.62,3),
           ('Stair03B','03B号_石阶','Landing03','MainPlatform',1.62,3.108,3),
           ('Stair09','09号_双跑石阶与休息平台','Landing09','MainPlatform',1.148,3.108,9),
           ('Ramp10','10号_连续缓坡与端部缓接','LowerPromenade','MainPlatform',.13,3.108,10)]
    cores={};profiles={}
    for name,source_name,lower,upper,lo,hi,ch in specs:
        tt=source_top(source_rows[source_name]);g=footprint(tt).difference(plants).buffer(0)
        flat=tt[np.ptp(tt[:,:,1],axis=1)<.003]
        if name=='Ramp10':
            v=np.unique(tt.reshape(-1,3),axis=0)
            low_points=v[v[:,1]<v[:,1].min()+.003][:,[0,2]]
            high_points=v[v[:,1]>v[:,1].max()-.003][:,[0,2]]
        else:
            low_level=flat[:,:,1].mean(axis=1).min();high_level=flat[:,:,1].mean(axis=1).max()
            low_points=np.unique(flat[np.abs(flat[:,:,1].mean(axis=1)-low_level)<.003].reshape(-1,3),axis=0)[:,[0,2]]
            high_points=np.unique(flat[np.abs(flat[:,:,1].mean(axis=1)-high_level)<.003].reshape(-1,3),axis=0)[:,[0,2]]
        a=low_points.mean(0);b=high_points.mean(0);axis=(b-a)/np.linalg.norm(b-a);side=np.array([-axis[1],axis[0]])
        if name=='Stair09':a=a-axis*.3
        half=min(np.ptp(low_points@side),np.ptp(high_points@side))/2-.12
        if half<.7:raise ValueError('Invalid source passage width '+name)
        cores[name]=g
        profiles[name]=dict(a=a,b=b,axis=axis,side=side,half=float(half),low=lo,high=hi,
                            lower_floor=lower,upper_floor=upper,channel_id=ch,source_name=source_name,top=tt)
    landing03=footprint(source_top(source_rows['03号_转向休息平台'],True)).difference(plants).buffer(0)
    plaza09=footprint(source_top(source_rows['金牛广场_抬高石铺平台'],True)).difference(plants).buffer(0)
    landing09=plaza09.intersection(Point(profiles['Stair09']['a']).buffer(6,resolution=24)).buffer(0)
    wide_steps=unary_union([footprint(source_top(source_rows[f'金牛广场_宽阶踏步{i:02d}'],True)) for i in range(1,7)]).buffer(0)
    # Approach the broad plaza treads beside the main stair, leaving clearance
    # from the main stair footprint rather than using its narrow outer corner.
    approach09=profiles['Stair09']['a']+profiles['Stair09']['side']*3
    high09=nearest_points(landing09.buffer(-.7),Point(approach09))[0]
    clear_lower=floor_g['LowerPromenade'].difference(plaza09.union(wide_steps).union(cores['Stair09']).buffer(.1)).buffer(-.3)
    lower_candidates=clear_lower.intersection(wide_steps.buffer(.7)).difference(cores['Stair09'].buffer(.4))
    if lower_candidates.is_empty:raise ValueError('No lower-floor approach beside the actual 09 plaza steps')
    low09=nearest_points(lower_candidates,high09)[0]
    a=np.array([low09.x,low09.y]);b=np.array([high09.x,high09.y]);axis=(b-a)/np.linalg.norm(b-a);side=np.array([-axis[1],axis[0]])
    access=LineString([a,b]).buffer(1.55,cap_style=2).intersection(wide_steps.buffer(.035)).difference(plants).buffer(0)
    if access.area<1:raise ValueError(f'09 access does not cross the source plaza wide steps: low={a}, high={b}, wide_bounds={wide_steps.bounds}, plaza_bounds={plaza09.bounds}, landing_area={landing09.area}')
    cores['Stair09Access']=access
    profiles['Stair09Access']=dict(a=a,b=b,axis=axis,side=side,half=1.4,low=.13,high=1.148,
                                  lower_floor='LowerPromenade',upper_floor='Landing09',channel_id=9,
                                  source_name='金牛广场_宽阶踏步01—06',top=None)
    all_core=unary_union(list(cores.values())).buffer(0)
    # The added landing floors replace the incorrect flat lower-floor patches.
    cut=unary_union([all_core,landing03,landing09]).buffer(0)
    floor_g['MainPlatform']=floor_g['MainPlatform'].difference(cut).buffer(0)
    floor_g['LowerPromenade']=floor_g['LowerPromenade'].difference(cut).buffer(0)
    floor_g['Landing03']=landing03.difference(all_core).buffer(0)
    floor_g['Landing09']=landing09.difference(all_core).buffer(0)
    fields['Landing03']=lambda x,z:1.62
    fields['Landing09']=lambda x,z:1.148
    debug=root/'artifacts/channel_connections_02_10/geometry_debug.json'
    debug.parent.mkdir(parents=True,exist_ok=True)
    debug.write_text(json.dumps(dict(floors={k:mapping(v) for k,v in floor_g.items()},cores={k:mapping(v) for k,v in cores.items()},profiles={k:dict(a=v['a'].tolist(),b=v['b'].tolist(),half=v['half'],lower=v['lower_floor'],upper=v['upper_floor']) for k,v in profiles.items()})),encoding='utf-8')
    added=[]
    for name,profile in profiles.items():
        p=profile;a=p['a'];b=p['b'];axis=p['axis'];side=p['side']
        try:
            ends=[goal_line(floor_g[floor],point,side,p['half'],fields[floor])
                  for floor,point in [(p['lower_floor'],a),(p['upper_floor'],b)]]
        except ValueError as exc:raise ValueError(name+': '+str(exc)) from exc
        g=cores[name]
        for line,point in zip(ends,[a,b]):
            pp=np.array(line)[:,[0,2]]
            g=g.union(MultiPoint([*pp,point-side*p['half'],point+side*p['half']]).convex_hull).buffer(0)
        if g.geom_type=='MultiPolygon':
            # Tread surfaces omit the vertical risers. Join these small gaps in
            # the continuous calculation surface, retaining obstacle holes.
            g=g.convex_hull.difference(plants).buffer(0)
        if g.geom_type!='Polygon' or len(polygon_parts(g.buffer(-.25)))!=1:
            raise ValueError('Disconnected calculation passage: '+name)
        # End flaps meet the actual floor planes; the tread run is continuous.
        lo=float(np.mean(np.array(ends[0])[:,1]));hi=float(np.mean(np.array(ends[1])[:,1]))
        denom=float((b-a)@axis)
        def smooth(x,z,a=a,axis=axis,denom=denom,lo=lo,hi=hi):
            return lo+(hi-lo)*float(np.clip((np.array([x,z])-a)@axis/denom,0,1))
        row=mesh(name,g,smooth,'ramp' if name.startswith('Ramp') else 'stair')
        row.update(explicit_goal_lines=ends,lower_floor=p['lower_floor'],upper_floor=p['upper_floor'],
                   source=p['source_name'],channel_id=p['channel_id'],direction='two_way',gated=False,
                   low_m=lo,high_m=hi,source_core_polygon=mapping(cores[name]))
        # Force the four explicit endpoint heights onto matching mesh vertices.
        for line in ends:
            for x,y,z in line:
                hits=[v for v in row['vertices'] if abs(v[0]-x)<1e-5 and abs(v[2]-z)<1e-5]
                if not hits:raise ValueError('Goal endpoint missing from triangulation: '+name)
                for v in hits:v[1]=y
        added.append(row)
    revised=[]
    for row in net['floors']:
        revised.append(clipped_floor(row,cut) if row['name'] in ['MainPlatform','LowerPromenade'] else row)
    revised+=[mesh('Landing03',floor_g['Landing03'],1.62),mesh('Landing09',floor_g['Landing09'],1.148)]
    net['floors']=revised;net['connections']+=added
    groups={2:['Stair02'],3:['Stair03A','Stair03B'],4:['Stair04'],5:['Stair05'],6:['Stair06'],7:['Ramp07'],8:['Stair08'],9:['Stair09Access','Stair09'],10:['Ramp10']}
    net['channel_passages']={str(k):dict(channel_id=k,connections=v) for k,v in groups.items()}
    net['revision']=dict(name='channels_02_10_bidirectional',source_project=str(SOURCE/'bund_v2038.mm'),
                         source_geometry=str(archive.relative_to(root)),source_blend_sha256=raw['source_sha256'],
                         modified_original_objects=['MainPlatform','LowerPromenade'],
                         added_objects=['Landing03','Landing09']+[r['name'] for r in added],
                         source_geometry_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                         scope='Source-aligned passage connections and required local landings; not full-site elevation calibration')
    output=root/'artifacts/bund_reference/network_layout.json';output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(net,ensure_ascii=False,indent=2),encoding='utf-8')
    return net,output


if __name__=='__main__':
    network,path=prepare_network()
    print(json.dumps(dict(network=str(path),floors=len(network['floors']),connections=len(network['connections']),
                          new_connections=network['revision']['added_objects']),ensure_ascii=False))
