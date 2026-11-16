"""Compile the supplied visitor loop to short, source-aligned native targets."""
import gzip,heapq,json,math
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import Point,Polygon,LineString,MultiPoint,box,mapping,shape
from shapely.ops import unary_union,linemerge,nearest_points,substring
from pyproj import Transformer
from prepare_channel_connections import source_top,footprint,mesh,goal_line,HeightField
from bund_behavior_config import load_config
from thin_behavior_nodes import thin_nodes
from reference_camera_overrides import apply_camera_overrides

ROOT=Path(__file__).resolve().parents[1]

class Navigator:
    def __init__(self,g):
        safe=g.buffer(-.35);parts=list(getattr(safe,'geoms',[safe]));self.g=max(parts,key=lambda p:p.area);self.cache=None
    def snap(self,p):
        q=nearest_points(self.g,Point(p))[0];return np.array([q.x,q.y])
    def path(self,a,b):
        a=self.snap(a);b=self.snap(b)
        if self.g.covers(LineString([a,b])):return [a.tolist(),b.tolist()]
        if self.cache is None:
            x0,z0,x1,z1=self.g.bounds;self.origin=np.array([math.floor(x0)-2,math.floor(z0)-2]);self.res=.75
            self.nx=int((x1-self.origin[0])/self.res)+3;self.nz=int((z1-self.origin[1])/self.res)+3
            xx,zz=np.meshgrid(self.origin[0]+np.arange(self.nx)*self.res,self.origin[1]+np.arange(self.nz)*self.res)
            self.cache=shapely.contains_xy(self.g,xx,zz)
        def node(p):
            q=np.rint((p-self.origin)/self.res).astype(int);candidates=[]
            for dz in range(-3,4):
                for dx in range(-3,4):
                    x,z=q+[dx,dz]
                    if 0<=x<self.nx and 0<=z<self.nz and self.cache[z,x]:candidates.append((np.linalg.norm(self.origin+[x*self.res,z*self.res]-p),(x,z)))
            if not candidates:raise ValueError('No grid point beside '+str(p))
            return min(candidates)[1]
        start,end=node(a),node(b);queue=[(0.,start)];cost={start:0.};prev={};done=False
        while queue:
            _,u=heapq.heappop(queue)
            if u==end:done=True;break
            for dx,dz in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                v=(u[0]+dx,u[1]+dz)
                if not (0<=v[0]<self.nx and 0<=v[1]<self.nz and self.cache[v[1],v[0]]):continue
                if dx and dz and not (self.cache[u[1],v[0]] and self.cache[v[1],u[0]]):continue
                c=cost[u]+math.hypot(dx,dz)
                if c<cost.get(v,1e30):cost[v]=c;prev[v]=u;heapq.heappush(queue,(c+math.dist(v,end),v))
        if not done:raise ValueError('Disconnected pavement between '+str(a)+' and '+str(b))
        path=[end]
        while path[-1]!=start:path.append(prev[path[-1]])
        points=[a.tolist()]+[(self.origin+np.array(p)*self.res).tolist() for p in reversed(path)]+[b.tolist()]
        # Visibility simplification never cuts a building or planting hole.
        result=[points[0]];i=0
        while i<len(points)-1:
            j=min(i+60,len(points)-1)
            while j>i+1 and not self.g.buffer(.02).covers(LineString([points[i],points[j]])):j-=1
            result.append(points[j]);i=j
        return result


def prepare():
    cfg=load_config(ROOT/'config/bund_behavior.json')
    reference=json.loads((ROOT/'config/bund_reference.json').read_text(encoding='utf8'))
    reference['cameras']=apply_camera_overrides(ROOT,reference['cameras'])
    net=json.loads(Path(reference['network_layout']).read_text(encoding='utf8'))
    with gzip.open(ROOT/'config/geometry/2026-11-12_behavior_pavements.json.gz','rt',encoding='utf8') as f:raw=json.load(f)
    source={r['name']:r for r in raw['meshes']}
    floors={r['name']:shape(r['polygon']) for r in net['floors']}
    fields={r['name']:HeightField(np.array(r['vertices'])[r['faces']]) for r in net['floors']}
    west=unary_union([footprint(source_top(r)) for r in raw['meshes'] if r['faces'] and '中山东一路' in r['name'] and '西侧' in r['name']]).intersection(box(-130,-245,32,-65))
    obs=unary_union([MultiPoint(r['points']).convex_hull for r in raw['active_building_footprints']]).buffer(.15)
    # Local repair of old, hidden white-box footprints at the road junction.
    repaired=[]
    for floor,source_name in [('NJ_Ground','南京东路_连续街面基板'),('RiverRoad','中山东一路_含南京东路口_连续主路')]:
        local=footprint(source_top(source[source_name])).intersection(box(-100,-100,20,40)).difference(obs)
        floors[floor]=floors[floor].union(local).buffer(0)
        level=-1.04 if floor=='NJ_Ground' else -1.17
        fields[floor]=lambda x,z,level=level:level
        repaired.append(mesh(floor,floors[floor],level))
    west=west.difference(obs.buffer(.1)).buffer(0)
    junction_marks=[footprint(source_top(r)) for r in raw['meshes'] if r['faces'] and r['name'].startswith('北京东路_支路斑马线')]
    west=west.union(unary_union(junction_marks).convex_hull.buffer(.35)).buffer(.12).buffer(-.12)
    parts=list(getattr(west,'geoms',[west]));west=min(parts,key=lambda p:p.distance(Point(21,-230)))
    floors['BC_WestNorthSidewalk']=west;fields['BC_WestNorthSidewalk']=lambda x,z:-1.04
    floor_rows=[mesh('BC_WestNorthSidewalk',west,-1.04)]
    conns=[]
    def connect(name,f1,f2,a,b,half=2.,kind='ramp'):
        a=np.array(a);b=np.array(b);axis=(b-a)/np.linalg.norm(b-a);side=np.array([-axis[1],axis[0]])
        lines=[]
        for f,p in [(f1,a),(f2,b)]:
            safe=floors[f].buffer(-.35);safe=max(list(getattr(safe,'geoms',[safe])),key=lambda g:g.area)
            lines.append(goal_line(safe,p,side,half,fields[f]))
        poly=MultiPoint([np.array(p)[[0,2]] for line in lines for p in line]).convex_hull
        ea=np.mean(np.array(lines[0])[:,[0,2]],axis=0);eb=np.mean(np.array(lines[1])[:,[0,2]],axis=0);ax=(eb-ea)/np.linalg.norm(eb-ea)
        lo=np.mean(np.array(lines[0])[:,1]);hi=np.mean(np.array(lines[1])[:,1]);length=np.linalg.norm(eb-ea)
        r=mesh(name,poly,lambda x,z:lo+(hi-lo)*np.clip((np.array([x,z])-ea)@ax/length,0,1),kind)
        for line in lines:
            for x,y,z in line:
                for vertex in r['vertices']:
                    if abs(vertex[0]-x)<1e-6 and abs(vertex[2]-z)<1e-6:vertex[1]=y
        r.update(explicit_goal_lines=lines,lower_floor=f1,upper_floor=f2,gated=True)
        conns.append(r);return r
    removed=[];ramp_mids={}
    for ch in [7,10]:
        old=next(r for r in net['connections'] if r['name']==f'Ramp{ch:02d}')
        removed.append(old['name']);vv=np.asarray(old['vertices']);field=HeightField(vv[old['faces']]);g=shape(old['polygon'])
        a,b=[np.mean(l,axis=0)[[0,2]] for l in old['explicit_goal_lines']];axis=(b-a)/np.linalg.norm(b-a);side=np.array([-axis[1],axis[0]]);length=np.linalg.norm(b-a)
        names=[];centres=[]
        for k in [1,2]:
            centre=a+(b-a)*k/3
            band=MultiPoint([centre+axis*u+side*v for u,v in [(-1.5,-20),(-1.5,20),(1.5,20),(1.5,-20)]]).convex_hull
            patch=g.intersection(band);name=f'BC_Ramp{ch:02d}Mid{k}'
            floors[name]=patch;fields[name]=field;floor_rows.append(mesh(name,patch,field));names.append(name);centres.append(centre)
        route_floors=['LowerPromenade']+names+['MainPlatform'];route_points=[a]+centres+[b];components=[]
        for k in range(3):
            name=f'BC_Ramp{ch:02d}_{k+1}';connect(name,route_floors[k],route_floors[k+1],route_points[k],route_points[k+1],1.8);components.append(name)
        ramp_mids[ch]=names
        net['channel_passages'][str(ch)]['connections']=components
    net['connections']=[r for r in net['connections'] if r['name'] not in removed]
    net['connections'] += [r for r in conns if r['name'].startswith('BC_Ramp')]
    connect('BC_CrossNanjingSouth','NJ_Ground','RiverRoad',[-12,12],[12,8],3.)
    connect('BC_ChenYiWestStair','RiverRoad','LowerPromenade',[13,0],[27,0],4.,'stair')
    connect('BC_NorthSidewalkJoin','NJ_Ground','BC_WestNorthSidewalk',[-5,-72],[13,-95],1.)
    connect('BC_CrossBeijing','BC_WestNorthSidewalk','LowerPromenade',[22,-225],[44,-229],3.)
    nav={k:Navigator(g) for k,g in floors.items()}
    roads=json.loads((ROOT/'config/sources/2026-11-12_南京东路道路定位.json').read_text(encoding='utf8'))
    tr=Transformer.from_crs(4326,32651,always_xy=True);lines=[]
    for r in roads['roads']:
        if r['name'] not in ['南京路步行街','南京东路']:continue
        pp=[]
        for lon,lat in r['geometry']:
            e,n=tr.transform(lon,lat);pp.append([e-355776.1107084543,3457272.9634662997-n])
        lines.append(LineString(pp))
    line=linemerge(unary_union(lines));assert line.geom_type=='LineString'
    if line.coords[0][0]>line.coords[-1][0]:line=LineString(list(line.coords)[::-1])
    # Actual Henan/Nanjing road crossing from the same OSM source.
    henan_s=line.project(Point(-491,125));hn=line.interpolate(henan_s)
    portals={};segments={};events={};counter=0
    def portal(p,floor,name=None,wide=False):
        nonlocal counter
        p=nav[floor].snap(p);counter+=1
        # Native approach maps erode floor edges for body clearance. Keep
        # platform waypoints away from the thin outer paving strip.
        if floor=='MainPlatform' and floors[floor].boundary.distance(Point(p))<1.8:
            q=nearest_points(floors[floor].buffer(-1.8),Point(p))[0];p=np.array([q.x,q.y])
        if name is None:name='BC_P_%03d'%counter
        key=(floor,round(p[0],1),round(p[1],1))
        for n,r in portals.items():
            if r['key']==list(key):return n
        y=fields[floor](*p)
        # Wide NJ goals permit both lanes to pass the same short target.
        radius=3.8 if wide else .75
        region=Point(p).buffer(radius,resolution=4).intersection(floors[floor].buffer(-.15))
        portals[name]=dict(position=[float(p[0]),float(y),float(p[1])],floor=floor,key=list(key),polygon=mapping(region))
        return name
    def path_segment(name,anchors,floor,wide=False):
        points=[]
        for a,b in zip(anchors,anchors[1:]):points+=nav[floor].path(a,b)[:-1]
        points.append(nav[floor].snap(anchors[-1]).tolist())
        result=[]
        for a,b in zip(points,points[1:]):
            n=max(1,math.ceil(math.dist(a,b)/cfg['max_target_gap_m']))
            result += [(np.array(a)+(np.array(b)-a)*i/n).tolist() for i in range(n)]
        result.append(points[-1])
        names=[]
        for p in result:
            pn=portal(p,floor,wide=wide)
            if not names or pn!=names[-1]:names.append(pn)
        segments[name]=names;return names
    def along(s1,s2):
        sub=substring(line,s1,s2);return list(sub.coords)
    west_s=12.;henan_start_s=henan_s-45;henan_after_s=henan_s+25;end_s=line.length-35
    path_segment('nj_west_to_henan',along(west_s,henan_s-38),'NJ_Ground',True)
    path_segment('nj_henan_to_east',along(henan_after_s,end_s),'NJ_Ground',True)
    path_segment('henan_cross',along(henan_s-38,henan_after_s),'NJ_Ground',True)
    entry_west=portal(line.interpolate(west_s).coords[0],'NJ_Ground','BC_EntryWest',True)
    entry_henan=portal(line.interpolate(henan_start_s).coords[0],'NJ_Ground','BC_EntryHenan',True)
    exit_west=portal(line.interpolate(west_s+3).coords[0],'NJ_Ground','BC_ExitWest',True)
    exit_henan=portal(line.interpolate(henan_start_s+3).coords[0],'NJ_Ground','BC_ExitHenan',True)
    def ends(row):return [np.array(l).mean(0)[[0,2]].tolist() for l in row['explicit_goal_lines']]
    cc={r['name']:r for r in conns};old={r['name']:r for r in net['connections']}
    for name in ['BC_CrossNanjingSouth','BC_CrossBeijing','BC_NorthSidewalkJoin','BC_ChenYiWestStair']:
        r=cc[name];a,b=ends(r)
        # Targets extend into each connected floor beyond the goal lines.
        v=np.array(b)-a;v/=np.linalg.norm(v)
        r['end_portals']=[portal(np.array(a)-v*1.7,r['lower_floor'],name+'_A'),portal(np.array(b)+v*1.7,r['upper_floor'],name+'_B')]
    def pos(n):return np.array(portals[n]['position'])[[0,2]].tolist()
    cy=portal([35,6],'LowerPromenade','BC_ChenYiSquare')
    # End of street -> southern crossing -> square; northern crossing is return.
    south=cc['BC_CrossNanjingSouth']['end_portals'];north=south;stairs=cc['BC_ChenYiWestStair']['end_portals'];bj=cc['BC_CrossBeijing']['end_portals'];join=cc['BC_NorthSidewalkJoin']['end_portals']
    path_segment('east_to_cross',[pos(segments['nj_henan_to_east'][-1]),pos(south[0])],'NJ_Ground',True)
    path_segment('road_to_cy_stair',[pos(south[1]),pos(stairs[0])],'RiverRoad')
    path_segment('stair_to_square',[pos(stairs[1]),pos(cy)],'LowerPromenade')
    path_segment('north_approach',[pos(segments['nj_henan_to_east'][-1]),[-25,-55],pos(join[0])],'NJ_Ground')
    path_segment('west_to_beijing',[pos(join[1]),[7,-120],[13,-180],pos(bj[0])],'BC_WestNorthSidewalk')
    # One continuous promenade itinerary, returning down channel 10.
    for ch in [2,3,4,5,6,7,10]:
        group=net['channel_passages'][str(ch)]['connections'];first=old[group[0]];last=old[group[-1]]
        a=ends(first)[0];b=ends(last)[1]
        low=portal(a,first.get('lower_floor','LowerPromenade'),'BC_Channel%02dLow'%ch)
        high=portal(b,last.get('upper_floor','MainPlatform'),'BC_Channel%02dHigh'%ch)
        mids=[]
        for name in ramp_mids.get(ch,[]):
            q=floors[name].representative_point();mids.append(portal([q.x,q.y],name,name+'_Target'))
        events['channel_%s'%ch]=dict(low=low,high=high,mid_portals=mids,connections=group)
        if ch!=10:
            path_segment('square_to_%02d'%ch,[pos(cy),pos(low)],'LowerPromenade')
            path_segment('beijing_to_%02d'%ch,[pos(bj[1]),pos(low)],'LowerPromenade')
    tour_anchors=[[60,-55],[64,-5],[63,75],[65,110],[71,190],[74,225],[82,251],[94,302],[110,351],[137,418],[144,448],pos(events['channel_10']['high'])]
    for ch in [2,3,4,5,6,7]:
        start=pos(events['channel_%s'%ch]['high']);remaining=[p for p in tour_anchors if p[1]>start[1]+5]
        path_segment('tour_%02d'%ch,[start]+remaining,'MainPlatform')
    path_segment('lower_return',[pos(events['channel_10']['low']),[133,445],[81,300],[44,170],[34,30],pos(stairs[1])],'LowerPromenade')
    path_segment('road_return',[pos(stairs[0]),pos(north[1])],'RiverRoad')
    path_segment('back_to_nanjing',[pos(north[0]),pos(segments['nj_henan_to_east'][-1])],'NJ_Ground',True)
    # Three south-side waiting regions at each crossing, plus upstream storage.
    queue_sets={}
    for qname,s in [('henan',henan_s-22),('zhongshan',line.length-23)]:
        qrows=[]
        for k in range(4):
            p=line.interpolate(s-k*11);t=np.array(line.interpolate(min(s-k*11+2,line.length)).coords[0])-np.array(line.interpolate(max(s-k*11-2,0)).coords[0]);t/=np.linalg.norm(t);right=np.array([-t[1],t[0]])
            center=np.array(p.coords[0])+right*4.5
            region=Polygon([center+t*a+right*b for a,b in [(-4,-2),(4,-2),(4,2),(-4,2)]]).intersection(floors['NJ_Ground'].buffer(-.5))
            if region.area<8:raise ValueError('Waiting region too small: '+qname+str(k))
            cp=region.representative_point();pn=portal([cp.x,cp.y],'NJ_Ground','BC_Q_'+qname+'_'+str(k+1))
            qrows.append(dict(name='BC_Wait_'+qname+'_'+str(k+1),portal=pn,polygon=mapping(region),floor='NJ_Ground',capacity=cfg['queue_zone_capacity'] if k<3 else None,formal_zone=k<3))
        queue_sets[qname]=qrows
    combined=dict(net);revised={r['name']:r for r in repaired};combined['floors']=[revised.get(r['name'],r) for r in net['floors']]+floor_rows;combined['connections']=net['connections']+[r for r in conns if not r['name'].startswith('BC_Ramp')]
    overlay=dict(floors=repaired+floor_rows,connections=conns,revision=dict(added_objects=[r['name'] for r in floor_rows+conns],modified_original_objects=list(revised)))
    result=dict(schema_version=1,parameters=cfg,source_reference_project=reference['output_dir']+'/bund_reference.mm',removed_connections=removed,source_road_geometry=roads['source'],nanjing_centerline=list(line.coords),henan_station_s=henan_s,portals=portals,segments=segments,events=events,queue_sets=queue_sets,overlay=overlay,network=combined,anchors=dict(entry_west=entry_west,entry_henan=entry_henan,exit_west=exit_west,exit_henan=exit_henan,chenyi_square=cy),cameras=reference['cameras'])
    result=thin_nodes(result,cfg['intermediate_node_fraction'])
    out=ROOT/cfg['geometry_layout'];out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    stats=result['node_reduction']
    print('BEHAVIOR_LAYOUT',len(result['portals']),'targets;',stats['original_intermediate_nodes'],'->',stats['retained_intermediate_nodes'],'intermediate nodes; maximum gap',round(stats['max_retained_target_gap_m'],3),'m')
    return result

if __name__=='__main__':prepare()
