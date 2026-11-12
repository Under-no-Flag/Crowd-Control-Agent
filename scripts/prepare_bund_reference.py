"""Prepare scenario geometry inputs without changing the supplied scene."""
import json
from pathlib import Path
from shapely.geometry import shape, Point
from shapely.ops import nearest_points
from reference_cameras import build_channel_cameras
from prepare_channel_connections import prepare_network

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path('E:/MassMotion/Bund_v2038_20261109')
net, network_path = prepare_network(ROOT)
floors = {r['name']: shape(r['polygon']) for r in net['floors']}
portals = {}
routes = []
connection_channels={name:group['channel_id'] for group in net['channel_passages'].values() for name in group['connections']}
compound_connections={'Stair03A','Stair03B','Stair09Access','Stair09'}

def place(name, xyz, floor):
    safe = floors[floor].buffer(-0.8)
    q = nearest_points(Point(xyz[0], xyz[2]), safe)[1]
    pt = [q.x, xyz[1], q.y]
    portals[name] = dict(position=pt, floor=floor, half_width=0.45)
    return name

for row in net['connections']:
    ends = [[sum(p[k] for p in line)/2 for k in range(3)] for line in row['explicit_goal_lines']]
    names = []
    for i, pt in enumerate(ends):
        other = ends[1-i]
        dx, dz = pt[0]-other[0], pt[2]-other[2]
        length = (dx*dx+dz*dz)**0.5
        pt = [pt[0]+1.7*dx/length, pt[1], pt[2]+1.7*dz/length]
        if 'lower_floor' in row:
            floor=[row['lower_floor'],row['upper_floor']][i]
        elif row['name'].startswith('Stair34_'):
            floor = ['MainPlatform', 'Platform34Raised'][i]
        elif i == 1:
            floor = 'MainPlatform'
        else:
            floor = min(['LowerPromenade','RiverRoad'], key=lambda f: floors[f].distance(Point(pt[0],pt[2])))
        names.append(place('RW_'+row['name']+['_low','_high'][i], pt, floor))
    if row['name'] not in compound_connections:
        for a,b,direction in [(0,1,'up'),(1,0,'down')]:
            route=dict(name='RW_'+row['name']+'_'+direction, origin=names[a], destination=names[b], count=18, start=0, arrival_duration=180, expected_connection=row['name'])
            if row['name'] in connection_channels:route.update(channel_id=connection_channels[row['name']],direction=direction)
            routes.append(route)

for channel,components in [(3,['Stair03A','Stair03B']),(9,['Stair09Access','Stair09'])]:
    low='RW_'+components[0]+'_low';high='RW_'+components[-1]+'_high'
    for origin,destination,direction,expected in [(low,high,'up',components),(high,low,'down',list(reversed(components)))]:
        routes.append(dict(name=f'RW_Channel{channel:02d}_{direction}',origin=origin,destination=destination,
                           count=18,start=0,arrival_duration=180,channel_id=channel,direction=direction,
                           expected_connections=expected))

# Sustained walking on the promenade and the street; all positions clipped to
# the actual walkable polygon, away from planting holes and boundaries.
for name,xyz,floor in [
    ('RW_platform_south',[81,3.124,-220],'MainPlatform'),
    ('RW_platform_north',[65,3.124,300],'MainPlatform'),
    ('RW_lower_south',[38,.14,-160],'LowerPromenade'),
    ('RW_lower_north',[45,.14,180],'LowerPromenade'),
    ('RW_NJ_west',[-170,-1.04,40],'NJ_Ground'),
    ('RW_NJ_east',[-8,-1.04,40],'NJ_Ground')]:
    place(name,xyz,floor)
for label,a,b,count in [
    ('river_north','RW_platform_south','RW_platform_north',100),
    ('river_south','RW_platform_north','RW_platform_south',100),
    ('lower_north','RW_lower_south','RW_lower_north',80),
    ('lower_south','RW_lower_north','RW_lower_south',80),
    ('NJ_east','RW_NJ_west','RW_NJ_east',60),
    ('NJ_west','RW_NJ_east','RW_NJ_west',60)]:
    routes.append(dict(name='RW_J_'+label,origin=a,destination=b,count=count,start=0,arrival_duration=180))

cameras, camera_provenance = build_channel_cameras(ROOT, net)
config = dict(source_project=str(SOURCE/'bund_v2038.mm'), output_dir=str(ROOT/'artifacts/bund_reference'), seed=20261110, threads=8, frame_rate=5, duration=660, portals=portals, routes=routes,
    cameras=cameras, camera_setup_provenance=camera_provenance,network_layout=str(network_path),network_revision=net['revision'])
(ROOT/'config/bund_reference.json').write_text(json.dumps(config,indent=2),encoding='utf8')
print('Routes:',len(routes),'population:',sum(r['count'] for r in routes))
print('Cameras:', [c['name'] for c in cameras])
print('Endpoints:',[(k,v['floor'],[round(x,2) for x in v['position']]) for k,v in portals.items()])
