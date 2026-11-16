"""Create a native visitor-loop project with short targets and gate-ready passages."""
import os,sys,json,copy,traceback,ast,xml.etree.ElementTree as ET
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');sys.path.insert(0,os.path.join(ROOT,'scripts'))
from reference_network_sdk import apply_network,patch_connector_goals
from reference_camera_sdk import patch_camera_fovs
from bund_behavior_routes import trip,allocate
from reference_camera_overrides import apply_camera_overrides

def height_field(row):
    triangles=[[row['vertices'][i] for i in face] for face in row['faces']]
    def height(x,z):
        values=[]
        for a,b,c in triangles:
            ux,uz=b[0]-a[0],b[2]-a[2];vx,vz=c[0]-a[0],c[2]-a[2];det=ux*vz-uz*vx
            if abs(det)<1e-10:continue
            u=((x-a[0])*vz-(z-a[2])*vx)/det;v=(ux*(z-a[2])-uz*(x-a[0]))/det
            if u>=-1e-5 and v>=-1e-5 and u+v<=1+1e-5:values.append(a[1]+u*(b[1]-a[1])+v*(c[1]-a[1]))
        if not values:raise ValueError('Goal outside floor '+row['name'])
        # The platform mesh contains overlapping paving skins. Native floor
        # mapping follows the lower skin where these coincide.
        return min(values) if row['name']=='MainPlatform' else max(values)
    return height

cfg=json.load(open(os.path.join(ROOT,'config/bund_behavior.json')))
layout=json.load(open(os.path.join(ROOT,cfg['geometry_layout']),encoding='utf8'))
layout['cameras']=apply_camera_overrides(ROOT,layout['cameras'])
out=os.path.join(ROOT,'artifacts/bund_behavior');os.makedirs(out,exist_ok=True)
target=os.path.join(out,'bund_behavior.mm');report=dict(success=False);p=None
try:
    source=layout['source_reference_project'];original=ET.parse(source)
    p=mm.Project.open(source)
    deleted={j.get_name() for j in p.get_journeys()}|set(layout['removed_connections'])
    for name in deleted:p.remove_and_delete_object(name)
    apply_network(mm,p,layout['overlay'])
    gates={name for group in layout['network']['channel_passages'].values() for name in group['connections']}
    gates|={r['name'] for r in layout['overlay']['connections']}
    connections={o.get_name():o for o in list(p.get_stairs())+list(p.get_ramps())+list(p.get_links())}
    for name in gates:connections[name].set_gated(True)
    p.set_working_directory(out);p.set_duration_in_seconds(cfg['duration_s']);p.set_frame_rate(cfg['frame_rate']);p.set_random_seed(cfg['seed'])
    profile=p.create_profile('BC_Visitor');profile.set_speed_distribution(mm.Distribution.create_normal(.9,1.7,1.3,.16))
    for name,r in layout['portals'].items():
        polygon=r['polygon']['coordinates'][0];y=r['position'][1]
        ob=p.create_portal(name,mm.MeshGeometry.create_flat_polygon(y,[mm.Vec2d(x,z) for x,z in polygon[:-1]]));ob.set_visible(False)
    for rows in layout['queue_sets'].values():
        for r in rows:
            points=r['polygon']['coordinates'][0];y=-1.04
            ob=p.create_wait_space(r['name'],mm.MeshGeometry.create_flat_polygon(y,[mm.Vec2d(x,z) for x,z in points[:-1]]));ob.set_spread_out_wait_style();ob.set_visible(True)
    native_routes=[]
    for origin,count in cfg['population'].items():
        for ch,n in allocate(count,cfg['up_channel_weights']).items():
            if not n:continue
            plan=trip(layout,origin,ch);actions=[]
            for item in plan:
                if 'node' in item:actions.append(mm.SeekPortalAction([p.get_portal(item['node']).get_id()],True))
                elif item['event']=='viewing_stop':actions.append(mm.WaitForDurationAction(mm.Distribution.create_constant(item['seconds']),mm.WaitStyle.spread_out()))
            j=p.create_journey(f'BC_Visit_{origin}_{ch:02d}')
            j.set_profile(profile.get_id());j.set_origins([p.get_portal(layout['anchors']['entry_west' if origin=='west_end' else 'entry_henan']).get_id()])
            j.set_assigned_destinations([p.get_portal(layout['anchors']['exit_west' if origin=='west_end' else 'exit_henan']).get_id()])
            j.set_population_evenly_over_interval(cfg['arrival_start_s'],cfg['arrival_duration_s'],n)
            j.set_initial_action(mm.ListAction(actions,mm.ListActionAssignment.GIVEN_ORDER))
            native_routes.append(dict(origin=origin,channel=ch,count=n,targets=sum('node' in i for i in plan)))
    p.save(target);p.close();p=None
    # SDK saves regenerate original stair goals: restore their source data,
    # carrying over only the intended native gate attributes.
    tree=ET.parse(target);objects=tree.getroot().find('Objects')
    for old in original.getroot().find('Objects'):
        if old.tag in deleted or old.tag in layout['overlay']['revision']['modified_original_objects']:continue
        new=objects.find(old.tag)
        if new is None:raise RuntimeError('Missing source object '+old.tag)
        replacement=copy.deepcopy(old)
        if old.tag in gates:
            old_attrs=replacement.find('Attributes');new_attrs=new.find('Attributes')
            for attr in new_attrs:
                if 'Gate' not in attr.tag:continue
                previous=old_attrs.find(attr.tag)
                if previous is not None:old_attrs.remove(previous)
                old_attrs.append(copy.deepcopy(attr))
        index=list(objects).index(new);objects.remove(new);objects.insert(index,replacement)
    tree.write(target,encoding='UTF-8',xml_declaration=True)
    # SDK 11.0 exposes gate enabling but not its default state. GUI baseline
    # must start open; runtime applies timed overrides independently.
    tree=ET.parse(target)
    for name in gates:
        data=tree.getroot().find('Objects/'+name+'/Attributes/AttrCEActorGateDefaultState/Data')
        if data is None:raise RuntimeError('Missing native gate default: '+name)
        data.find('EnumString').set('v','CommandOpen');data.find('EnumValue').set('v','0')
    tree.write(target,encoding='UTF-8',xml_declaration=True)
    patch_connector_goals(target,layout['overlay']);patch_camera_fovs(target,layout['cameras'])
    # SDK wait-space mesh creation leaves its goal curve at the origin.
    # Drape all portal goals on the actual floor, including ramp landings.
    tree=ET.parse(target);objects=tree.getroot().find('Objects')
    for row in layout['network']['floors']:
        data=objects.find(row['name']+'/Attributes/AttrSurfaceMapResolution/Data')
        if data is not None:
            grid=cfg['navigation_grid_m'];data.find('EnumString').set('v',{.1:'SurfaceMapResolution10cm',.2:'SurfaceMapResolution20cm',.5:'SurfaceMapResolution50cm'}[grid]);data.find('EnumValue').set('v',str({.1:2,.2:1,.5:0}[grid]))
    fields={r['name']:height_field(r) for r in layout['network']['floors']}
    for name,row in layout['portals'].items():
        body=objects.find(name+'/Body');field=fields[row['floor']]
        for path,offset in [('Geometry/Geometry0/Vertices',0),('Attributes/AttrPortalGoalPointPositions/Data',.01)]:
            element=body.find(path);values=ast.literal_eval(element.get('v'))
            for i in range(0,len(values),3):values[i+1]=field(values[i],values[i+2])+offset
            element.set('v','['+','.join('%.9f'%v for v in values)+']')
    for group in layout['queue_sets'].values():
        for row in group:
            center=layout['portals'][row['portal']]['position'];x,y,z=center
            objects.find(row['name']+'/Body/Geometry/Geometry1/CurveData/RawPoints').set('v',str([x-.8,y+.04,z,x,y+.04,z,x+.8,y+.04,z]))
    tree.write(target,encoding='UTF-8',xml_declaration=True)
    p=mm.Project.open(target)
    connections={o.get_name():o for o in list(p.get_stairs())+list(p.get_ramps())}
    direction_map={}
    for name in gates:
        ob=connections[name];assert ob.is_gated(),name
        box_y=ob.get_box_goal_line().get_midpoint().get_y();ball_y=ob.get_ball_goal_line().get_midpoint().get_y()
        row=next(r for r in layout['network']['connections'] if r['name']==name)
        a=row['explicit_goal_lines'][0];a_mid=[sum(v[k] for v in a)/len(a) for k in range(3)]
        box=ob.get_box_goal_line().get_midpoint();ball=ob.get_ball_goal_line().get_midpoint()
        distance=lambda v:sum((x-y)**2 for x,y in zip([v.get_x(),v.get_y(),v.get_z()],a_mid))
        direction_map[name]=dict(up='BOX_TO_BALL' if box_y<ball_y else 'BALL_TO_BOX',a_to_b='BOX_TO_BALL' if distance(box)<distance(ball) else 'BALL_TO_BOX',box_y=box_y,ball_y=ball_y)
    report.update(success=True,project=target,floors=len(p.get_floors()),stairs=len(p.get_stairs()),ramps=len(p.get_ramps()),targets=len(layout['portals']),journeys=native_routes,gated_connections=sorted(gates),direction_map=direction_map,cameras=len(p.get_bookmarks()))
except Exception:report['error']=traceback.format_exc()
finally:
    if p:p.close()
    json.dump(report,open(os.path.join(out,'build_report.json'),'w'),indent=2)
print('BEHAVIOR_BUILD',report['success'],report.get('error',''))
