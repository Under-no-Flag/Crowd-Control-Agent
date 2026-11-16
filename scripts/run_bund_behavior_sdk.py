"""Run native pedestrian motion, with timed routing and physical waiting tasks."""
import os,sys,json,csv,time,math,random,traceback,collections,hashlib
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');sys.path.insert(0,os.path.join(ROOT,'scripts'))
from bund_behavior_routes import trip,after_zhongshan,up_and_return,allocate,return_leg,add_nodes
from reference_network_sdk import preserve_source_objects
from bund_behavior_config import load_config

experiment=None
if os.environ.get('PAPER_B_RUN_CONFIG'):
    from paper_b_runtime import ExperimentRuntime
    experiment=ExperimentRuntime(os.environ['PAPER_B_RUN_CONFIG'])
cfg=load_config(experiment.spec['behavior_config'] if experiment else os.path.join(ROOT,'config/bund_behavior.json'))
layout=json.load(open(os.path.join(ROOT,cfg['geometry_layout']),encoding='utf8'))
build=json.load(open(os.path.join(ROOT,'artifacts/bund_behavior/build_report.json')))
preset=os.environ.get('BUND_BEHAVIOR_PRESET','mixed_controls')
if preset not in cfg['presets']:raise ValueError('Unknown behavior preset '+preset)
out=experiment.spec['output_dir'] if experiment else os.path.join(ROOT,'artifacts/bund_behavior',preset)
os.makedirs(out,exist_ok=True)
if experiment and os.path.exists(os.path.join(out,'run_report.json')):raise RuntimeError('Refusing to overwrite an experiment run')
source=os.path.join(ROOT,'artifacts/bund_behavior/bund_behavior.mm')
report=dict(success=False,phase='opening',preset=preset,seed=cfg['seed'],trajectory_hz=cfg['frame_rate'])
p=sim=None;started=time.time();events=[];actors={};pending=[];status={};rows=0
rng=random.Random(cfg['seed']);ports=layout['portals'];params=layout['parameters']
def sha(path):
    with open(path,'rb') as stream:return hashlib.sha256(stream.read()).hexdigest()
json.dump(dict(parameters=cfg,layout_file=cfg['geometry_layout'],preset=preset,source_project=source,source_project_sha256=sha(source),layout_sha256=sha(os.path.join(ROOT,cfg['geometry_layout'])),runner_sha256=sha(os.path.join(ROOT,'scripts/run_bund_behavior_sdk.py'))),open(os.path.join(out,'effective_config.json'),'w'),indent=2)
def persist():json.dump(report,open(os.path.join(out,'run_report.json'),'w'),indent=2)
def log(kind,t,**values):events.append(dict(event=kind,time_s=round(t,3),**values))
def controls(t):
    if preset=='normal':return {}
    return next((w for w in cfg['control_windows'] if w['start_s']<=t<w['end_s']),{})
def mode(ch,t):return controls(t).get('channel_modes',{}).get(str(ch),'two_way')
def allowed(ch,direction,t):return mode(ch,t) in ['two_way','up_only' if direction=='up' else 'down_only']
def polygon_contains(points,pos):
    x,z=pos[0],pos[2];inside=False
    for a,b in zip(points,points[1:]):
        if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
def distance(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def platform_plan(origin,down_ch,pos):
    row=layout['events']['channel_'+str(down_ch)];target=ports[row['high']]['position'];out=[dict(event='viewing_stop',seconds=0)]
    nodes=[n for n,p in ports.items() if p['floor']=='MainPlatform' and min(pos[2],target[2])<p['position'][2]<max(pos[2],target[2])]
    nodes.sort(key=lambda n:ports[n]['position'][2],reverse=pos[2]>target[2])
    add_nodes(out,nodes+[row['high']],'approach_down_channel');out.append(dict(event='down_entry',channel=down_ch))
    add_nodes(out,list(reversed(row['mid_portals']))+[row['low']],'down_channel');out.append(dict(event='down_complete',channel=down_ch))
    return out+return_leg(layout,origin,down_ch)
def seek(r,name,t):
    a=r['agent'];a.clear_goal_direction_override();a.clear_tasks();a.add_task_as_active(mm.SeekPortalTask(port_ids[name],True));r.update(mode='travel',target=name,issued_s=t)
def wait(r,t,space=None,viewing=False):
    a=r['agent'];a.clear_goal_direction_override();a.clear_tasks()
    style=mm.WaitStyle.assigned_wait_space([wait_ids[space]]) if space else mm.WaitStyle.spread_out()
    if viewing and experiment and experiment.platform_seed and experiment.platform_seed.get('wait_style')=='stand_still':style=mm.WaitStyle.stand_still()
    a.add_task_as_active(mm.WaitForeverTask(style));r.update(mode='waiting',issued_s=t)
def station(pos):
    best=(1e30,0.,None,None);offset=0.
    for a,b in zip(centerline,centerline[1:]):
        dx=b[0]-a[0];dz=b[1]-a[1];length=math.hypot(dx,dz)
        u=max(0.,min(1.,((pos[0]-a[0])*dx+(pos[2]-a[1])*dz)/(length*length)))
        point=(a[0]+u*dx,a[1]+u*dz);d=math.hypot(pos[0]-point[0],pos[2]-point[1])
        if d<best[0]:best=(d,offset+u*length,point,(dx/length,dz/length))
        offset+=length
    return best
def advance(r,t):
    while r['index']<len(r['plan']):
        item=r['plan'][r['index']]
        if 'node' in item:seek(r,item['node'],t);return
        event=item['event']
        if event=='queue':
            q=queues[item['queue']]
            if q.enabled(t):q.add(r,t);return
        elif event=='choose_up':
            north=item.get('north',False);weights=cfg['diverted_up_channel_weights'] if north else cfg['up_channel_weights']
            options=[int(ch) for ch,w in weights.items() if w>0 and allowed(int(ch),'up',t)]
            if not options:wait(r,t);r['mode']='hold_choose';return
            old=r['channel']
            if north or old not in options:r['channel']=rng.choices(options,weights=[weights[str(ch)] for ch in options])[0]
            r['north']=north;r['plan']=r['plan'][:r['index']+1]+up_and_return(layout,r['origin'],r['channel'],north,r['down_channel'])
            log('channel_choice',t,agent_id=r['id'],north_diverted=north,preferred=old,selected=r['channel'])
        elif event in ['channel_entry','down_entry']:
            ch=item['channel'];direction='up' if event=='channel_entry' else 'down'
            if not allowed(ch,direction,t):wait(r,t);r.update(mode='hold_channel',hold_channel=ch,hold_direction=direction);return
            log('channel_commit',t,agent_id=r['id'],channel=ch,direction=direction,mode=mode(ch,t))
        elif event in ['up_complete','down_complete']:
            r[event]=True;log(event,t,agent_id=r['id'],channel=item['channel'])
        elif event=='viewing_stop':
            seconds=experiment.dwell_seconds(r,t,item['seconds']) if experiment else item['seconds']
            wait(r,t,viewing=True);r.update(mode='viewing',resume_s=t+seconds);r['index']+=1
            log('viewing_start',t,agent_id=r['id'],resume_s=r['resume_s'])
            return
        elif event=='exit':
            r['agent'].clear_goal_direction_override();r['agent'].exit_simulation();r['mode']='exiting';log('route_exit',t,agent_id=r['id'],origin=r['origin'],channel=r['channel'],north=r.get('north',False));return
        r['index']+=1

class Queue:
    def __init__(self,name):
        self.name=name;self.rows=layout['queue_sets'][name];self.members=[[],[],[]];self.overflow=[];self.draining=[[],[],[]];self.next_batch=cfg['batch_interval_s'];self.batch=0;self.crossing=[];self.was_enabled=False;self.max_reserved=[0,0,0];self.max_physical=[0,0,0];self.max_overflow=0
    def enabled(self,t):return bool(controls(t).get('batch_release') or (self.name=='zhongshan' and controls(t).get('north_diversion')))
    def in_zone(self,aid,k):
        r=actors.get(aid);return bool(r and polygon_contains(self.rows[k]['polygon']['coordinates'][0],r['position']))
    def assign(self,r,k,t):
        # Assigned wait styles constrain waiting; they do not reliably move
        # an agent from a distant approach into the selected waiting region.
        seek(r,self.rows[k]['portal'],t);r.update(mode='queue_approach',queue=self.name,zone=k)
        (self.members[k] if k<3 else self.overflow).append(r['id']);log('queue_assign',t,agent_id=r['id'],queue=self.name,zone=k+1)
    def add(self,r,t):
        for k in range(3):
            if not self.draining[k] and len(self.members[k])<cfg['queue_zone_capacity']:
                self.assign(r,k,t);return
        self.assign(r,3,t)
    def resume(self,aid,t,north=False,reason='batch'):
        r=actors[aid]
        r.pop('queue',None);r.pop('zone',None)
        if self.name=='zhongshan':r['plan']=r['plan'][:r['index']+1]+after_zhongshan(layout,r['origin'],r['channel'],north,r['down_channel'])
        r['index']+=1
        # Leave the queue forward rather than walking back to its approach node.
        while r['index']<len(r['plan']) and 'node' in r['plan'][r['index']]:
            item=r['plan'][r['index']];target=ports[item['node']]
            if item['stage'] not in ['nj_out','direct_crossing'] or target['floor']!='NJ_Ground':break
            if station(target['position'])[1]>=station(r['position'])[1]-1:break
            r['index']+=1
        r['released_north']=north;advance(r,t)
    def tick(self,t):
        enabled=self.enabled(t)
        for k in range(3):
            self.draining[k]=[aid for aid in self.draining[k] if self.in_zone(aid,k)]
            self.max_reserved[k]=max(self.max_reserved[k],len(self.members[k]))
            self.max_physical[k]=max(self.max_physical[k],sum(self.in_zone(aid,k) for aid in actors))
        self.max_overflow=max(self.max_overflow,len(self.overflow))
        if self.was_enabled and not enabled:
            ids=[a for group in self.members+[self.overflow] for a in group];self.members=[[],[],[]];self.overflow=[];self.draining=[[],[],[]];self.crossing=[]
            for aid in ids:self.resume(aid,t)
            log('queue_window_end',t,queue=self.name,released=len(ids))
        self.was_enabled=enabled
        if not enabled:return
        # Do not send a rear cohort into a region until its old occupants leave.
        for k in [0,1]:
            if self.members[k] or self.draining[k]:continue
            ready=[aid for aid in self.members[k+1] if self.in_zone(aid,k+1)]
            if ready and len(ready)==len(self.members[k+1]):
                self.members[k+1]=[];self.draining[k+1]=ready[:]
                for aid in ready:self.assign(actors[aid],k,t)
                log('queue_advance',t,queue=self.name,from_zone=k+2,to_zone=k+1,count=len(ready))
        while self.overflow and not self.draining[2] and len(self.members[2])<cfg['queue_zone_capacity']:
            self.assign(actors[self.overflow.pop(0)],2,t)
        # Direct crossing is kept open until the actual released cohort clears.
        if self.crossing:
            if self.name=='henan':self.crossing=[aid for aid in self.crossing if aid in actors and station(actors[aid]['position'])[1]<layout['henan_station_s']+12]
            else:self.crossing=[aid for aid in self.crossing if aid in actors and 'BC_CrossNanjingSouth' not in actors[aid]['seen_floors']]
        if t<self.next_batch:return
        self.next_batch+=cfg['batch_interval_s']
        ready=[aid for aid in self.members[0] if self.in_zone(aid,0)]
        if not ready or self.crossing or self.draining[0]:return
        released=ready[:cfg['batch_max_people']];self.members[0]=[a for a in self.members[0] if a not in released];self.draining[0]+=released
        north=self.name=='zhongshan' and controls(t).get('north_diversion') and cfg['diversion_batch_pattern'][self.batch%len(cfg['diversion_batch_pattern'])]=='north'
        self.batch+=1
        if self.name=='zhongshan' and not north:self.crossing=released[:]
        if self.name=='henan':self.crossing=released[:]
        for aid in released:self.resume(aid,t,bool(north))
        log('batch_release',t,queue=self.name,batch=self.batch,north_diverted=bool(north),agent_ids=released,count=len(released),control_active=True)

persist()
try:
    if not build['success']:raise RuntimeError('Behavior project was not built successfully')
    p=mm.Project.open(source)
    if experiment:
        p.set_duration_in_seconds(cfg['duration_s']);p.set_frame_rate(cfg['frame_rate']);p.set_random_seed(cfg['seed'])
        report['native_project_seed']=p.get_random_seed()
    # The saved project has native GUI journeys. SDK scheduling replaces their
    # births, with identical demand, so live decisions never duplicate agents.
    for j in list(p.get_journeys()):p.remove_and_delete_object(j.get_name())
    port_ids={name:p.get_portal(name).get_id() for name in ports}
    wait_ids={r['name']:p.get_wait_space(r['name']).get_id() for rows_ in layout['queue_sets'].values() for r in rows_}
    walk_names={str(o.get_id()):o.get_name() for o in p.get_objects()}
    conn_ids={name:p.get_walkable_object(name).get_id() for name in build['gated_connections']}
    centerline=layout['nanjing_centerline'];queues={name:Queue(name) for name in layout['queue_sets']}
    opts=mm.SimulationOptions();opts.set_thread_count(cfg['threads']);opts.add_extra_goals(list(port_ids.values())+list(wait_ids.values()))
    if experiment:opts.set_random_seed(cfg['seed'])
    report.update(phase='initializing',extra_goals=len(port_ids)+len(wait_ids));persist()
    sim=mm.Simulation.create(p,'VisitorBehavior',os.path.join(out,'behavior.mmdb'),opts)
    report.update(valid=sim.is_valid(),issues=[i.get_summary()+': '+i.get_description() for i in sim.get_issues()],initialization_seconds=time.time()-started);persist()
    if not sim.is_valid():raise RuntimeError('Native behavior simulation is invalid')
    schedule=[];down_rng=random.Random(cfg['seed']+7919)
    for origin,count in cfg['population'].items():
        channels=[ch for ch,n in allocate(count,cfg['up_channel_weights']).items() for _ in range(n)];rng.shuffle(channels)
        down_channels=[ch for ch,n in allocate(count,cfg['down_channel_weights']).items() for _ in range(n)] if cfg.get('down_channel_weights') else [cfg['down_channel']]*count
        if cfg.get('down_channel_weights'):down_rng.shuffle(down_channels)
        for i,ch in enumerate(channels):schedule.append((cfg['arrival_start_s']+(i+.5)*cfg['arrival_duration_s']/count,origin,ch,down_channels[i]))
    schedule.sort();cursor=0;profile=p.get_profile('BC_Visitor').get_id();last_window=None;max_active=0;keep_right_frames=right_frames=0;record={}
    if experiment:experiment.save_schedule(schedule)
    def native_direction(name,key='up'):return getattr(mm.ConnectionObjectDirection,build['direction_map'][name][key])
    def opposite(value):return mm.ConnectionObjectDirection.BALL_TO_BOX if value==mm.ConnectionObjectDirection.BOX_TO_BALL else mm.ConnectionObjectDirection.BOX_TO_BALL
    with open(os.path.join(out,'trajectories.csv'),'w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['frame','time_s','agent_id','x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps','desired_speed_mps','floor','initial_goal','current_goal','intended_final_goal','stage','origin','selected_up_channel','queue','queue_zone','selected_down_channel','hold_channel','hold_direction','controller_mode'])
        while not sim.is_done():
            t=sim.get_clock().get_current_second();frame=sim.get_current_frame();window=json.dumps(controls(t),sort_keys=True)
            if experiment:experiment.before_step(actors,t,sim)
            if window!=last_window:
                for cid in conn_ids.values():sim.open_gate(cid)
                for ch,group in layout['network']['channel_passages'].items():
                    state=mode(int(ch),t);parts=group['connections'];first,last=parts[0],parts[-1]
                    if state in ['closed','down_only']:sim.close_gate(conn_ids[first],native_direction(first))
                    if state in ['closed','up_only']:sim.close_gate(conn_ids[last],opposite(native_direction(last)))
                    log('gate_mode',t,channel=int(ch),mode=state)
                last_window=window
            while cursor<len(schedule) and schedule[cursor][0]<=t+1e-7:
                _,origin,ch,down_ch=schedule[cursor];cursor+=1;entry=layout['anchors']['entry_west' if origin=='west_end' else 'entry_henan']
                if experiment and experiment.platform_seed is not None:
                    req=mm.AgentRequest(p.get_floor('MainPlatform').get_id());req.set_position(mm.Vec3d(*experiment.platform_seed['positions'][cursor-1]));req.set_profile(profile)
                else:
                    req=mm.AgentRequest(port_ids[entry]);req.set_profile(profile);req.set_goal(port_ids[entry])
                a=sim.request_new_agent(req);pending.append((a,origin,ch,down_ch))
            for r in list(actors.values()):
                a=r['agent'];state=r['mode']
                if state=='travel':
                    target=ports[r['target']]
                    near=r['floor']==target['floor'] and distance(r['position'],target['position'])<=(4.0 if r['plan'][r['index']].get('stage') in ['nj_out','nj_return'] else 1.0)
                    if r['floor']==target['floor']=='NJ_Ground' and r['plan'][r['index']].get('stage') in ['nj_out','nj_return']:
                        forward=1 if r['plan'][r['index']]['stage']=='nj_out' else -1
                        near=near or forward*(station(r['position'])[1]-station(target['position'])[1])>=0
                    if t-r['issued_s']>=.4 and (not a.has_current_goal() or near):r['index']+=1;advance(r,t)
                    elif controls(t).get('keep_right') and r['plan'][r['index']].get('stage') in ['nj_out','nj_return'] and r['floor']=='NJ_Ground':
                        dist,s,point,tangent=station(r['position']);forward=1 if r['plan'][r['index']]['stage']=='nj_out' else -1
                        if dist<12:
                            dx,dz=tangent;right=(-dz*forward,dx*forward);goal=[point[0]+dx*forward*8+right[0]*cfg['right_hand_lane_offset_m'],point[1]+dz*forward*8+right[1]*cfg['right_hand_lane_offset_m']]
                            vx=goal[0]-r['position'][0];vz=goal[1]-r['position'][2];length=math.hypot(vx,vz)
                            if length:a.set_goal_direction_override(mm.Vec3d(vx/length,0,vz/length))
                            keep_right_frames+=1
                            if (r['position'][0]-point[0])*right[0]+(r['position'][2]-point[1])*right[1]>.25:right_frames+=1
                    else:a.clear_goal_direction_override()
                elif state=='queue_approach':
                    q=queues[r['queue']]
                    if q.in_zone(r['id'],r['zone']):wait(r,t,q.rows[r['zone']]['name']);r['mode']='queue'
                elif state=='viewing' and t>=r['resume_s']:advance(r,t)
                elif state=='hold_choose':advance(r,t)
                elif state=='hold_channel' and allowed(r['hold_channel'],r['hold_direction'],t):advance(r,t)
            if frame%int(cfg['frame_rate'])==0:
                for q in queues.values():q.tick(t)
            crossing=queues['zhongshan']
            out_direction=native_direction('BC_CrossNanjingSouth','a_to_b')
            if crossing.enabled(t) and not crossing.crossing:sim.close_gate(conn_ids['BC_CrossNanjingSouth'],out_direction)
            else:sim.open_gate(conn_ids['BC_CrossNanjingSouth'],out_direction)
            summary=sim.step();t=sim.get_clock().get_current_second()
            for a,origin,ch,down_ch in pending:
                aid=a.get_id();r=dict(id=aid,agent=a,origin=origin,channel=ch,down_channel=down_ch,plan=trip(layout,origin,ch,down_ch),index=0,seen_floors=[],mode='new',position=xyz(a.get_position()),floor=walk_names.get(str(a.get_current_floor_id()),'?'));actors[aid]=r
                if experiment and experiment.platform_seed is not None:r['plan']=platform_plan(origin,down_ch,r['position'])
                record[aid]=dict(origin=origin,preferred_channel=ch,seen_floors=[],created_at=t);advance(r,t)
            pending=[]
            for a in summary.get_deleted_agents():
                aid=a.get_id();status[aid]='success' if a.has_exited_with_success() else 'error'
                if aid in actors:
                    record[aid].update(selected_up_channel=actors[aid]['channel'],north_diverted=actors[aid].get('north',False),up_complete=actors[aid].get('up_complete',False),down_complete=actors[aid].get('down_complete',False));actors.pop(aid)
            for a in sim.get_all_agents():
                aid=a.get_id()
                if aid not in actors:continue
                r=actors[aid];r['position']=xyz(a.get_position());r['floor']=walk_names.get(str(a.get_current_floor_id()),'?')
                if not r['seen_floors'] or r['seen_floors'][-1]!=r['floor']:r['seen_floors'].append(r['floor']);record[aid]['seen_floors']=r['seen_floors'][:]
                stage=r['plan'][r['index']].get('stage',r['mode']) if r['index']<len(r['plan']) else r['mode']
                velocity=xyz(a.get_velocity());initial=walk_names.get(str(a.get_initial_goal_id()),'') if a.has_initial_goal() else '';current=walk_names.get(str(a.get_current_goal_id()),'') if a.has_current_goal() else ''
                final=layout['anchors']['exit_west' if r['origin']=='west_end' else 'exit_henan']
                writer.writerow([sim.get_current_frame(),round(t,3),aid,*r['position'],*velocity,a.get_speed(),a.get_desired_unconstrained_speed(),r['floor'],initial,current,final,stage,r['origin'],r['channel'],r.get('queue',''),r.get('zone',''),r['down_channel'],r.get('hold_channel',''),r.get('hold_direction',''),r['mode']]);rows+=1
            max_active=max(max_active,len(actors))
            if sim.get_current_frame()%int(100*cfg['frame_rate'])==0:report.update(phase='simulating',time_s=t,created=len(record),active=len(actors),exited=dict(collections.Counter(status.values())),elapsed_seconds=time.time()-started);persist();stream.flush()
    report.update(phase='complete',native_done=sim.is_done(),time_s=sim.get_clock().get_current_second(),created=len(record),active_at_end=len(actors),exits=dict(collections.Counter(status.values())),trajectory_rows=rows,max_active=max_active,keep_right_frame_fraction=right_frames/keep_right_frames if keep_right_frames else None,queues={name:dict(max_reserved=q.max_reserved,max_physical=q.max_physical,max_overflow=q.max_overflow,batches=q.batch) for name,q in queues.items()},elapsed_seconds=time.time()-started)
    json.dump(record,open(os.path.join(out,'agent_audit.json'),'w'),indent=2);json.dump(events,open(os.path.join(out,'control_events.json'),'w'),indent=2)
    del sim;sim=None
    # Keep original native journeys in the replay project for later reuse.
    p.close();p=mm.Project.open(source);excluded=[]
    if layout.get('channel_subset'):
        excluded=[j.get_name() for j in p.get_journeys()]
        for name in excluded:p.remove_and_delete_object(name)
    if experiment:p.set_frame_rate(cfg['frame_rate']);p.set_duration_in_seconds(cfg['duration_s']);p.set_random_seed(cfg['seed'])
    run=p.create_simulation_run('VisitorBehaviorReplay');run.connect(os.path.join(out,'behavior.mmdb'));replay=os.path.join(out,'bund_behavior_replay.mm');p.save(replay);preserve_source_objects(source,replay,excluded)
    report['success']=report['created']==sum(cfg['population'].values()) and report['exits'].get('error',0)==0 and report['active_at_end']==0 and all(r.get('up_complete') and r.get('down_complete') for r in record.values())
    if experiment:
        report['success']=report['native_done'] and abs(report['time_s']-cfg['duration_s'])<.21 and report['created']==sum(cfg['population'].values()) and report['exits'].get('error',0)==0 and report['created']==report['active_at_end']+sum(report['exits'].values()) and experiment.snapshot_written
        report.update(experiment.finish(),window_complete=report['success'],evacuation_complete=report['active_at_end']==0)
except Exception:report.update(phase='failed',error=traceback.format_exc())
finally:
    if sim:del sim
    if p:p.close()
    persist()
print('BEHAVIOR_RUN',preset,report['success'],report.get('error',''))
