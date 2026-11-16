"""Check saved native trajectories independently of controller completion flags."""
import argparse,collections,csv,gzip,hashlib,json,math,sqlite3,sys
from pathlib import Path
from shapely.geometry import shape,MultiPoint,Point
from shapely.ops import unary_union
from bund_behavior_routes import trip,after_zhongshan

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--preset',choices=['normal','mixed_controls'],required=True)
args=parser.parse_args();out=ROOT/'artifacts/bund_behavior'/args.preset
cfg=json.loads((ROOT/'config/bund_behavior.json').read_text(encoding='utf8'))
layout=json.loads((ROOT/cfg['geometry_layout']).read_text(encoding='utf8'))
run=json.loads((out/'run_report.json').read_text());events=json.loads((out/'control_events.json').read_text())
audit=json.loads((out/'agent_audit.json').read_text());errors=[]
def require(condition,message):
    if not condition:errors.append(message)

gaps=[]
for origin in cfg['population']:
    for ch in cfg['up_channel_weights']:
        for plan in [trip(layout,origin,int(ch)),after_zhongshan(layout,origin,int(ch),True)]:
            nodes=[layout['portals'][i['node']] for i in plan if 'node' in i]
            for a,b in zip(nodes,nodes[1:]):
                d=math.dist(a['position'],b['position']);limit=cfg['max_retained_target_gap_m'] if a['floor']==b['floor'] else cfg['maximum_transition_gap_m']
                require(d<=limit+1e-5,'Target gap exceeds limit');gaps.append(d)
raw=json.loads(gzip.open(ROOT/'config/geometry/2026-11-12_behavior_pavements.json.gz','rt',encoding='utf8').read())
buildings=unary_union([MultiPoint(r['points']).convex_hull for r in raw['active_building_footprints']])
overlaps={r['name']:shape(r['polygon']).intersection(buildings).area for r in layout['overlay']['connections']}
require(all(a<1e-5 for a in overlaps.values()),'New connector overlaps visible building footprint')
with sqlite3.connect(out/'behavior.mmdb') as database:
    integrity=database.execute('PRAGMA quick_check').fetchone()[0]
require(integrity=='ok','Native database integrity failed')
require(run['success'] and run['native_done'] and not run['issues'],'Native run failed or has issues')
require(run['created']==sum(cfg['population'].values())==run['exits'].get('success',0),'Population conservation failed')
require(run['active_at_end']==0 and not run['exits'].get('error',0),'Incomplete or erroneous exits')

paths=collections.defaultdict(list);times=collections.defaultdict(list);last={};observed_ids=set();row_count=0;illegal=[]
queue_assignments=collections.defaultdict(list)
for event in events:
    if event['event']=='queue_assign':queue_assignments[str(event['agent_id'])].append(event)
physical_queue_visits=set();assigned_queue_visits=set();zone_polygons={(name,k):shape(r['polygon']) for name,group in layout['queue_sets'].items() for k,r in enumerate(group)}
queue_rows=collections.Counter();origins=collections.Counter()
with (out/'trajectories.csv').open(newline='') as stream:
    for r in csv.DictReader(stream):
        row_count+=1;aid=r['agent_id'];observed_ids.add(aid);floor=r['floor'];t=float(r['time_s'])
        if aid not in last:origins[r['origin']]+=1
        if last.get(aid)!=floor:
            paths[aid].append(floor);times[aid].append((t,floor));last[aid]=floor
        if r['queue']:
            key=(r['queue'],int(r['queue_zone']));queue_rows[key]+=1;assigned_queue_visits.add((aid,*key))
            if zone_polygons[key].covers(Point(float(r['x_m']),float(r['z_m']))):physical_queue_visits.add((aid,*key))
require(row_count==run['trajectory_rows'],'Saved trajectory row count mismatch')
require(set(audit)==observed_ids,'Agent audit and trajectory IDs differ')
channel_counts=collections.Counter();north_count=0
for aid,record in audit.items():
    channel=record['selected_up_channel'];channel_counts[channel]+=1;north_count+=bool(record.get('north_diverted'))
    path=paths[aid];expected=layout['events'][f'channel_{channel}']['connections']
    require(all(name in path for name in expected),f'{aid}: selected up-channel not actually traversed')
    down=layout['events']['channel_10']['connections']
    require(all(name in path for name in down),f'{aid}: channel 10 not traversed')
    require('MainPlatform' in path and 'LowerPromenade' in path,f'{aid}: platform tour missing')
    require(path[-1]=='NJ_Ground',f'{aid}: final position not on Nanjing Road')
    if record.get('north_diverted'):
        require('BC_WestNorthSidewalk' in path and 'BC_CrossBeijing' in path,f'{aid}: north-diversion crossing absent')
    else:require('BC_CrossNanjingSouth' in path,f'{aid}: direct crossing absent')
    # Check real native entries, rather than trusting planned channel commits.
    for t,floor in times[aid]:
        for ch,group in layout['network']['channel_passages'].items():
            if floor not in group['connections']:continue
            state=next((w.get('channel_modes',{}).get(ch,'two_way') for w in cfg['control_windows'] if w['start_s']<=t<w['end_s']),'two_way') if args.preset!='normal' else 'two_way'
            direction='down' if int(ch)==10 else 'up'
            if state not in ['two_way',direction+'_only']:illegal.append((aid,t,ch,direction,state))
require(not illegal,'A prohibited native channel traversal occurred')
batches=[e for e in events if e['event']=='batch_release'];north_batches=[e for e in batches if e['queue']=='zhongshan']
if args.preset=='mixed_controls':
    require(0<north_count<len(audit),'North diversion did not split only part of the population')
    require(len(north_batches)>=3,'Fewer than three diversion batches observed')
    require(all(e['north_diverted']==(cfg['diversion_batch_pattern'][i%len(cfg['diversion_batch_pattern'])]=='north') for i,e in enumerate(north_batches)),'Diversion sequence differs from configured alternating batches')
    require(all(e['count']<=cfg['batch_max_people'] for e in batches),'Release exceeded batch capacity')
    for name,q in run['queues'].items():
        require(max(q['max_reserved'])<=cfg['queue_zone_capacity'],name+': queue reservation capacity exceeded')
        require(any(e['event']=='queue_advance' and e['queue']==name for e in events),name+': no physical rear-zone advance recorded')
        require(all(any(visit[1:]==(name,k) for visit in physical_queue_visits) for k in range(3)),name+': a formal waiting zone was never physically used')
    require(run['keep_right_frame_fraction'] is not None and run['keep_right_frame_fraction']>.8,'Keep-right position fraction below demo check')
else:require(not batches and north_count==0,'Normal preset unexpectedly activated controls')

report=dict(success=not errors,preset=args.preset,errors=errors,created=run['created'],successful_exits=run['exits'].get('success',0),trajectory_rows=row_count,origins=dict(origins),up_channel_counts=dict(channel_counts),north_diverted=north_count,direct=len(audit)-north_count,zhongshan_batch_directions=['north' if e['north_diverted'] else 'direct' for e in north_batches],batches_by_junction=dict(collections.Counter(e['queue'] for e in batches)),queue_advances=sum(e['event']=='queue_advance' for e in events),physical_queue_agent_zone_visits=len(physical_queue_visits),queue_statistics=run['queues'],keep_right_frame_fraction=run['keep_right_frame_fraction'],max_target_gap_m=max(gaps),connector_visible_building_overlap_m2=overlaps,native_database_integrity=integrity,illegal_native_channel_entries=illegal,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [out/'behavior.mmdb',out/'trajectories.csv',out/'effective_config.json']})
(out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in report.items() if k not in ['sha256','connector_visible_building_overlap_m2']},indent=2))
sys.exit(0 if report['success'] else 1)
