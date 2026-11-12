"""MassMotionConsole: generate 1000 actual walkers, retain full reference truth."""
import os,json,csv,traceback,time,copy,xml.etree.ElementTree as ET
import massmotion_11_0 as mm
root=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');out=os.path.join(root,'artifacts','platform_1000');cfg=json.load(open(os.path.join(out,'reference_design.json')))
p=None;sim=None;report=dict(success=False,phase='opening',seed=cfg['seed'],requested=cfg['count'])
def persist():json.dump(report,open(os.path.join(out,'reference_report.json'),'w'),indent=2)
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
def preserve(path):
    tr=ET.parse(path);obs=tr.getroot().find('Objects')
    for old in ET.parse(cfg['source_project']).getroot().find('Objects'):
        new=obs.find(old.tag);index=list(obs).index(new);obs.remove(new);obs.insert(index,copy.deepcopy(old))
    tr.write(path,encoding='UTF-8',xml_declaration=True)
persist()
try:
    p=mm.Project.open(cfg['source_project'])
    for j in p.get_journeys():j.set_enabled(False)
    p.set_working_directory(out);p.set_start_time_in_seconds(0);p.set_duration_in_seconds(57);p.set_frame_rate(5);p.set_random_seed(cfg['seed'])
    profile=p.create_profile('Dense_Walkers');profile.set_speed_distribution(mm.Distribution.create_normal(.7,1.3,1.,.15))
    goals={}
    for g in cfg['goals']:
        x,y,z=g['position'];w=.5;ob=p.create_portal(g['name'],mm.MeshGeometry.create_flat_polygon(y,[mm.Vec2d(x-w,z-w),mm.Vec2d(x+w,z-w),mm.Vec2d(x+w,z+w),mm.Vec2d(x-w,z+w)]));ob.set_visible(False);goals[g['name']]=ob
    p.save(os.path.join(out,'dense_reference.mm'));preserve(os.path.join(out,'dense_reference.mm'))
    opts=mm.SimulationOptions();opts.set_thread_count(8);opts.add_extra_goals([o.get_id() for o in goals.values()]);report['phase']='initializing';persist();start=time.time()
    sim=mm.Simulation.create(p,'DenseReference',os.path.join(out,'reference.mmdb'),opts)
    report.update(initialization_seconds=time.time()-start,issues=[i.get_summary()+': '+i.get_description() for i in sim.get_issues()]);persist()
    if not sim.is_valid():raise RuntimeError('Invalid dense reference network')
    pending=[]
    for row in cfg['agents']:
        req=mm.AgentRequest(p.get_walkable_object(row['surface']).get_id());req.set_position(mm.Vec3d(*row['position']));req.set_profile(profile.get_id());req.set_goal(goals[row['goal']].get_id());pending.append((row,sim.request_new_agent(req)))
    sim.create_agents();assert all(a.exists() for row,a in pending),'Native agent creation failed'
    for row,a in pending:a.assume_control();a.disallow_adjustment();a.move_to(mm.Vec3d(*row['position']),mm.Vec3d(0,0,0))
    sim.choose_agent_targets();sim.move_agents()
    for row,a in pending:a.move_to(a.get_position(),mm.Vec3d(0,0,0))
    sim.step();local0=sim.get_clock().get_current_second()
    for row,a in pending:a.allow_adjustment();a.release_control()
    names={str(o.get_id()):o.get_name() for o in p.get_objects()};counts=[];rows=0
    with open(os.path.join(out,'trajectories.csv'),'w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['frame','time_s','agent_id','x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps','desired_speed_mps','floor','initial_goal','current_goal'])
        for step in range(276):
            t=cfg['reference_start_global_s']+sim.get_clock().get_current_second()-local0;active=sim.get_all_agents();counts.append(dict(time_s=round(t,6),active=len(active)))
            for a in active:
                initial=names.get(str(a.get_initial_goal_id()),'') if a.has_initial_goal() else ''
                current=names.get(str(a.get_current_goal_id()),'') if a.has_current_goal() else ''
                writer.writerow([step,round(t,6),a.get_id()]+xyz(a.get_position())+xyz(a.get_velocity())+[a.get_speed(),a.get_desired_unconstrained_speed(),names.get(str(a.get_current_floor_id()),'?'),initial,current]);rows+=1
            if step%25==0:report.update(phase='simulating',global_time_s=t,active=len(active),rows=rows);persist();stream.flush()
            sim.step()
    sim.stop();del sim;sim=None;p.get_simulation_runs()[-1].connect(os.path.join(out,'reference.mmdb'));p.save(os.path.join(out,'dense_reference_replay.mm'));preserve(os.path.join(out,'dense_reference_replay.mm'))
    report.update(success=True,phase='complete',created=len(pending),trajectory_rows=rows,counts=counts,intentional_stop_at_budget=True,global_time_offset_s=65-local0)
except Exception:report.update(phase='failed',error=traceback.format_exc())
finally:
    if sim:del sim
    if p:p.close()
    persist()
print('DENSE_REFERENCE',report['success'],report.get('error',''),flush=True)
