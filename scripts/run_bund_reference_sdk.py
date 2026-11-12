"""Native 5 Hz trajectories, velocities and hidden goals with a saved replay."""
import os, sys, json, csv, traceback, time, collections
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
sys.path.insert(0,os.path.join(ROOT,'scripts'))
from reference_network_sdk import preserve_source_objects
cfg=json.load(open(os.path.join(ROOT,'config','bund_reference.json')))
out=os.environ.get('BUND_RUN_OUTPUT_DIR',cfg['output_dir']); os.makedirs(out,exist_ok=True);p=None;sim=None
source_project=os.environ.get('BUND_RUN_PROJECT',os.path.join(out,'bund_reference.mm'))
network=json.load(open(cfg['network_layout'],encoding='utf-8'))
by_connection={r['name']:r for r in network['connections']}
json.dump(dict(configuration=cfg,execution_output_dir=out,source_project=source_project),open(os.path.join(out,'effective_config.json'),'w'),indent=2)
report=dict(success=False,phase='opening',seed=cfg['seed'],threads=cfg['threads'],dt_seconds=1.0/cfg['frame_rate'])
def persist():
    json.dump(report,open(os.path.join(out,'run_report.json'),'w'),indent=2)
persist()
try:
    p=mm.Project.open(source_project)
    opts=mm.SimulationOptions();opts.set_thread_count(cfg['threads'])
    report['phase']='initializing';persist();started=time.time()
    sim=mm.Simulation.create(p,'BundReference',os.path.join(out,'reference.mmdb'),opts)
    report.update(valid=sim.is_valid(),initialization_seconds=time.time()-started,issues=[i.get_summary()+': '+i.get_description() for i in sim.get_issues()]);persist()
    if not sim.is_valid():raise RuntimeError('Invalid simulation')
    names={str(o.get_id()):o.get_name() for o in p.get_objects()}
    goal_routes={str(p.get_portal(r['destination']).get_id()):r for r in cfg['routes']}
    tracks={}; statuses={}; rows=0; peak=0
    with open(os.path.join(out,'trajectories.csv'),'w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['frame','time_s','agent_id','x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps','desired_speed_mps','floor','initial_goal','current_goal'])
        while not sim.is_done():
            summary=sim.step(); frame=sim.get_current_frame();t=sim.get_clock().get_current_second()
            agents=sim.get_all_agents();peak=max(peak,len(agents))
            for a in agents:
                aid=a.get_id();pos=a.get_position();vel=a.get_velocity()
                initial=names.get(str(a.get_initial_goal_id()),'') if a.has_initial_goal() else ''
                goal=names.get(str(a.get_current_goal_id()),'') if a.has_current_goal() else ''
                floor=names.get(str(a.get_current_floor_id()),'?')
                writer.writerow([frame,round(t,6),aid,pos.get_x(),pos.get_y(),pos.get_z(),vel.get_x(),vel.get_y(),vel.get_z(),a.get_speed(),a.get_desired_unconstrained_speed(),floor,initial,goal]);rows+=1
                tr=tracks.setdefault(aid,dict(initial_goal=initial,first_time=t,seen_floors=[],min_y=pos.get_y(),max_y=pos.get_y()))
                if not tr['seen_floors'] or tr['seen_floors'][-1]!=floor:tr['seen_floors'].append(floor)
                tr.update(last_time=t,min_y=min(tr['min_y'],pos.get_y()),max_y=max(tr['max_y'],pos.get_y()))
            for a in summary.get_deleted_agents():
                statuses[a.get_id()]='success' if a.has_exited_with_success() else 'error'
            if frame%100==0:
                report.update(phase='simulating',time_s=t,active=len(agents),created=len(tracks),trajectory_rows=rows,elapsed_seconds=time.time()-started);persist();stream.flush()
    report.update(phase='complete',native_done=sim.is_done(),time_s=sim.get_clock().get_current_second(),created=len(tracks),active_at_end=len(sim.get_all_agents()),peak_active=peak,trajectory_rows=rows,exit_status_counts=dict(collections.Counter(statuses.values())))
    checks=[]
    for r in cfg['routes']:
        group=[(aid,tr) for aid,tr in tracks.items() if tr['initial_goal']==r['destination']]
        expected=r.get('expected_connections',[r['expected_connection']] if r.get('expected_connection') else [])
        sequence=[cfg['portals'][r['origin']]['floor']]
        for connection in expected:
            row=by_connection[connection]
            next_floor=(row['upper_floor'] if sequence[-1]==row['lower_floor'] else row['lower_floor']) if 'lower_floor' in row else cfg['portals'][r['destination']]['floor']
            sequence.extend([connection,next_floor])
        def crossed(track):
            cursor=iter(track['seen_floors'])
            return all(any(actual==wanted for actual in cursor) for wanted in sequence)
        passed=sum(crossed(tr) for aid,tr in group) if expected else None
        checks.append(dict(route=r['name'],expected=r['count'],observed=len(group),connection=r.get('expected_connection'),connections=expected,
                           expected_floor_sequence=sequence,crossed=passed,channel_id=r.get('channel_id'),direction=r.get('direction'),
                           successful_exits=sum(statuses.get(aid)=='success' for aid,tr in group)))
    channel_checks=[r for r in checks if r['channel_id'] is not None]
    assert {(r['channel_id'],r['direction']) for r in channel_checks}=={(i,d) for i in range(2,11) for d in ['up','down']}
    all_channels=all(r['observed']==r['expected']==r['crossed']==r['successful_exits'] for r in channel_checks)
    report.update(route_checks=checks,channel_checks=channel_checks,all_channels_02_10_both_directions=all_channels,
                  all_connections_both_directions=all(r['crossed'] and r['crossed']>0 for r in checks if r['connections']),elapsed_seconds=time.time()-started)
    json.dump(tracks,open(os.path.join(out,'agent_tracks.json'),'w'),indent=2)
    del sim;sim=None
    run=p.get_simulation_runs()[-1];run.connect(os.path.join(out,'reference.mmdb'))
    p.save(os.path.join(out,'bund_reference_replay.mm'))
    preserve_source_objects(source_project,os.path.join(out,'bund_reference_replay.mm'))
    report['success']=report['native_done'] and report['created']==sum(r['count'] for r in cfg['routes']) and report['all_connections_both_directions'] and all_channels and report['exit_status_counts'].get('error',0)==0
except Exception:
    report.update(phase='failed',error=traceback.format_exc())
finally:
    if sim:del sim
    if p:p.close()
    persist()
print('REFERENCE_RUN',report['success'],report.get('error',''))
