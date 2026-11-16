"""Run the saved GUI journeys unchanged, proving the normal native itinerary."""
import os,sys,json,csv,time,traceback,collections,hashlib
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');sys.path.insert(0,os.path.join(ROOT,'scripts'))
from bund_behavior_config import load_config
from reference_network_sdk import preserve_source_objects
cfg=load_config(os.path.join(ROOT,'config/bund_behavior.json'));layout=json.load(open(os.path.join(ROOT,cfg['geometry_layout']),encoding='utf8'))
out=os.path.join(ROOT,'artifacts/bund_behavior/normal');os.makedirs(out,exist_ok=True);source=os.path.join(ROOT,'artifacts/bund_behavior/bund_behavior.mm')
report=dict(success=False,phase='opening',preset='normal',execution='unchanged native GUI journey events',seed=cfg['seed'],trajectory_hz=cfg['frame_rate']);p=sim=None;start=time.time()
def sha(path):return hashlib.sha256(open(path,'rb').read()).hexdigest()
def persist():json.dump(report,open(os.path.join(out,'run_report.json'),'w'),indent=2)
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
json.dump(dict(parameters=cfg,preset='normal',source_project=source,source_project_sha256=sha(source),layout_sha256=sha(os.path.join(ROOT,cfg['geometry_layout'])),runner_sha256=sha(os.path.join(ROOT,'scripts/run_bund_behavior_normal_sdk.py'))),open(os.path.join(out,'effective_config.json'),'w'),indent=2)
try:
    persist();p=mm.Project.open(source);names={str(o.get_id()):o.get_name() for o in p.get_objects()}
    options=mm.SimulationOptions();options.set_thread_count(cfg['threads'])
    report['phase']='initializing';persist();sim=mm.Simulation.create(p,'VisitorBehaviorNormal',os.path.join(out,'behavior.mmdb'),options)
    report.update(valid=sim.is_valid(),issues=[i.get_summary()+': '+i.get_description() for i in sim.get_issues()],initialization_seconds=time.time()-start);persist()
    if not sim.is_valid():raise RuntimeError('Native normal journeys failed initialization')
    records={};statuses={};rows=0;peak=0
    connection_to_channel={name:int(ch) for ch,group in layout['network']['channel_passages'].items() for name in group['connections']}
    with open(os.path.join(out,'trajectories.csv'),'w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['frame','time_s','agent_id','x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps','desired_speed_mps','floor','initial_goal','current_goal','intended_final_goal','stage','origin','selected_up_channel','queue','queue_zone'])
        while not sim.is_done():
            summary=sim.step();t=sim.get_clock().get_current_second();frame=sim.get_current_frame();agents=sim.get_all_agents();peak=max(peak,len(agents))
            for a in agents:
                aid=a.get_id();floor=names.get(str(a.get_current_floor_id()),'?');initial=names.get(str(a.get_initial_goal_id()),'') if a.has_initial_goal() else ''
                origin='west_end' if initial==layout['anchors']['exit_west'] else 'henan_junction'
                r=records.setdefault(aid,dict(origin=origin,north_diverted=False,seen_floors=[],created_at=t,selected_up_channel=None,up_complete=False,down_complete=False))
                if not r['seen_floors'] or r['seen_floors'][-1]!=floor:r['seen_floors'].append(floor)
                channel=connection_to_channel.get(floor)
                if channel in range(2,8) and r['selected_up_channel'] is None:r['selected_up_channel']=channel
                if floor=='MainPlatform' and r['selected_up_channel'] is not None:r['up_complete']=True
                if floor=='LowerPromenade' and any(n.startswith('BC_Ramp10_') for n in r['seen_floors']):r['down_complete']=True
                stage='native_journey';current=names.get(str(a.get_current_goal_id()),'') if a.has_current_goal() else ''
                writer.writerow([frame,round(t,3),aid,*xyz(a.get_position()),*xyz(a.get_velocity()),a.get_speed(),a.get_desired_unconstrained_speed(),floor,initial,current,initial,stage,origin,r['selected_up_channel'],'','']);rows+=1
            for a in summary.get_deleted_agents():statuses[a.get_id()]='success' if a.has_exited_with_success() else 'error'
            if frame%500==0:report.update(phase='simulating',time_s=t,created=len(records),active=len(agents),exited=dict(collections.Counter(statuses.values())),elapsed_seconds=time.time()-start);persist();stream.flush()
    report.update(phase='complete',native_done=sim.is_done(),time_s=sim.get_clock().get_current_second(),created=len(records),active_at_end=len(sim.get_all_agents()),exits=dict(collections.Counter(statuses.values())),trajectory_rows=rows,max_active=peak,keep_right_frame_fraction=None,queues={name:dict(max_reserved=[0]*3,max_physical=[0]*3,max_overflow=0,batches=0) for name in layout['queue_sets']},elapsed_seconds=time.time()-start)
    json.dump(records,open(os.path.join(out,'agent_audit.json'),'w'),indent=2);json.dump([],open(os.path.join(out,'control_events.json'),'w'))
    del sim;sim=None;p.close();p=mm.Project.open(source);run=p.create_simulation_run('VisitorBehaviorNormalReplay');run.connect(os.path.join(out,'behavior.mmdb'));replay=os.path.join(out,'bund_behavior_replay.mm');p.save(replay);preserve_source_objects(source,replay)
    report['success']=report['created']==sum(cfg['population'].values()) and report['exits'].get('error',0)==0 and report['active_at_end']==0 and all(r['up_complete'] and r['down_complete'] for r in records.values())
except Exception:report.update(phase='failed',error=traceback.format_exc())
finally:
    if sim:del sim
    if p:p.close()
    persist()
print('BEHAVIOR_NATIVE_NORMAL',report['success'],report.get('error',''))
