"""MassMotionConsole entry: separate injection smoke check and estimated run."""
import os,json,math,time,traceback,sqlite3,xml.etree.ElementTree as ET,copy
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');OUT=os.environ.get('BUND_INIT_OUT',os.path.join(ROOT,'artifacts','platform_initializer'))
state=json.load(open(os.path.join(OUT,'estimated_state.json')));ensemble=json.load(open(os.path.join(OUT,'state_ensemble.json')))
report=dict(success=False,phase='opening',source='estimated_state.json',reference_truth_read=False);p=None;sim=None
def persist():json.dump(report,open(os.path.join(OUT,'injection_report.json'),'w'),indent=2)
def vec(v):return mm.Vec3d(*v)
def distance(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
def xyz(v):return [v.get_x(),v.get_y(),v.get_z()]
def preserve_source_objects(path):
    tree=ET.parse(path);objects=tree.getroot().find('Objects')
    for ob in ET.parse(r'E:\MassMotion\Bund_v2038_20261109\bund_v2038.mm').getroot().find('Objects'):
        old=objects.find(ob.tag)
        if old is None:raise RuntimeError('Missing retained source object '+ob.tag)
        i=list(objects).index(old);objects.remove(old);objects.insert(i,copy.deepcopy(ob))
    tree.write(path,encoding='UTF-8',xml_declaration=True)
def surface_y(row,pos):
    x,z=pos[0],pos[2]
    for face in row['faces']:
        a,b,c=[row['vertices'][i] for i in face];dx1,dz1=b[0]-a[0],b[2]-a[2];dx2,dz2=c[0]-a[0],c[2]-a[2];det=dx1*dz2-dx2*dz1
        if abs(det)<1e-10:continue
        u=((x-a[0])*dz2-(z-a[2])*dx2)/det;v=(dx1*(z-a[2])-dz1*(x-a[0]))/det
        if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6:return a[1]+u*(b[1]-a[1])+v*(c[1]-a[1])
    raise RuntimeError('Smoke point outside mesh')
def native_request_surface(row):
    # Raised-floor / stair upper landings are coplanar, overlapping geometry.
    # Native movement assigns shared points to the raised floor. Lower landing
    # ownership is route-sensitive: preserve existing observed-agent requests;
    # the anonymous hybrid sampler excludes those ambiguous shared areas.
    # Preserve
    # the inference label, but request the equivalent legal native owner.
    if row['surface'].startswith('Stair34_'):
        for name in ['Platform34Raised']:
            floor=next(r for r in net['floors'] if r['name']==name)
            try:
                if abs(surface_y(floor,row['position_m'])-row['position_m'][1])<1e-5:return name
            except RuntimeError:pass
    return row['surface']
def portal(name,pos):
    x,y,z=pos;w=.25
    ob=p.create_portal(name,mm.MeshGeometry.create_flat_polygon(y,[mm.Vec2d(x-w,z-w),mm.Vec2d(x+w,z-w),mm.Vec2d(x+w,z+w),mm.Vec2d(x-w,z+w)]));ob.set_visible(False);return ob
def create_run(name):
    opts=mm.SimulationOptions();opts.set_thread_count(8);opts.add_extra_goals([ob.get_id() for ob in goals.values()])
    report['phase']='initializing_'+name;persist();start=time.time()
    ss=mm.Simulation.create(p,name,os.path.join(OUT,name+'.mmdb'),opts)
    issues=[i.get_summary()+': '+i.get_description() for i in ss.get_issues()]
    if not ss.is_valid():raise RuntimeError('Invalid native network '+str(issues))
    report[name+'_initialization']=dict(seconds=time.time()-start,issues=issues);persist();return ss
def inject(ss,rows):
    pending=[]
    for row in rows:
        row=dict(row,original_surface=row['surface'],surface=native_request_surface(row))
        ob=p.get_walkable_object(row['surface'])
        req=mm.AgentRequest(ob.get_id());req.set_position(vec(row['position_m']));req.set_profile(profile.get_id())
        if row.get('goal'):req.set_goal(goals[row['goal']].get_id())
        agent=ss.request_new_agent(req);pending.append((row,agent))
    ss.create_agents()
    existing=[(row,a) for row,a in pending if a.exists()]
    if len(existing)!=len(rows):raise RuntimeError('Failed creation '+str(len(existing))+'/'+str(len(rows)))
    for row,a in existing:
        a.assume_control();a.disallow_adjustment();a.move_to(vec(row['position_m']),vec(row['velocity_mps']))
    ss.choose_agent_targets();ss.move_agents()
    # Native Floors flatten their slightly nonplanar input mesh. Preserve the
    # estimated state, and record a separate native canonical target. Never
    # silently relabel this projection as exact recovery of the input height.
    canonical={};projection=[]
    for row,a in existing:
        actual=xyz(a.get_position());delta=[x-y for x,y in zip(actual,row['position_m'])]
        projection.append(dict(estimated_id=row['estimated_id'],input_surface=row['original_surface'],native_requested_surface=row['surface'],input_position=row['position_m'],native_canonical_position=actual,delta_m=delta))
        if math.hypot(delta[0],delta[2])>.002 or abs(delta[1])>.05:raise RuntimeError('Native projection outside explicit 5cm vertical / 2mm horizontal adapter bound')
        if names.get(str(a.get_current_floor_id()))!=row['surface']:raise RuntimeError('Native projection changed requested surface: '+json.dumps(dict(estimated_id=row['estimated_id'],expected=row['surface'],actual=names.get(str(a.get_current_floor_id())),position=actual,input_position=row['position_m'])))
        canonical[a.get_id()]=actual;a.move_to(vec(actual),vec(row['velocity_mps']))
    ss.step()
    checks=[]
    for row,a in existing:
        actual=xyz(a.get_position());vel=xyz(a.get_velocity())
        checks.append(dict(estimated_id=row['estimated_id'],native_id=a.get_id(),expected_surface=row['surface'],actual_surface=names.get(str(a.get_current_floor_id()),'?'),position_error_m=distance(actual,canonical[a.get_id()]),raw_input_position_difference_m=distance(actual,row['position_m']),geometry_projection=next(c for c in projection if c['estimated_id']==row['estimated_id']),velocity_error_mps=distance(vel,row['velocity_mps']),position=actual,velocity=vel,controlled_local_time_s=ss.get_clock().get_current_second()))
    for row,a in existing:a.allow_adjustment();a.release_control()
    before={a.get_id():xyz(a.get_velocity()) for row,a in existing}
    ss.step();released=[]
    for row,a in existing:
        if a.exists():released.append(dict(native_id=a.get_id(),position=xyz(a.get_position()),velocity=xyz(a.get_velocity()),speed_change_mps=distance(before[a.get_id()],xyz(a.get_velocity())),surface=names.get(str(a.get_current_floor_id()),'?'),has_goal=a.has_current_goal()))
    return checks,released,existing
try:
    p=mm.Project.open(r'E:\MassMotion\Bund_v2038_20261109\bund_v2038.mm')
    for j in p.get_journeys():j.set_enabled(False)
    p.set_working_directory(OUT);p.set_start_time_in_seconds(0);p.set_frame_rate(5);p.set_duration_in_seconds(32);p.set_random_seed(20261111)
    profile=p.create_profile('Init_EstimatedAdults');profile.set_speed_distribution(mm.Distribution.create_normal(.7,1.9,1.3,.2))
    goals={g['name']:portal(g['name'],g['position']) for g in state['goals']}
    names={str(o.get_id()):o.get_name() for o in p.get_objects()}
    p.save(os.path.join(OUT,'initialized_geometry.mm'));preserve_source_objects(os.path.join(OUT,'initialized_geometry.mm'))
    net=json.load(open(r'E:\MassMotion\Bund_v2038_20261109\config\network_layout.json',encoding='utf8'))
    smoke=[]
    for r in [r for r in net['connections'] if r['name'].startswith('Stair34_')][1:9]:
        lines=r['explicit_goal_lines'];lo=[sum(q[j] for q in lines[0])/2 for j in range(3)];hi=[sum(q[j] for q in lines[1])/2 for j in range(3)]
        for alpha,sign in [(.3,1),(.7,-1)]:
            pos=[a*(1-alpha)+b*alpha for a,b in zip(lo,hi)];pos[1]=surface_y(r,pos);delta=[b-a for a,b in zip(lo,hi)];norm=math.sqrt(sum(v*v for v in delta))
            smoke.append(dict(estimated_id='smoke_'+r['name']+'_'+str(sign),surface=r['name'],position_m=pos,velocity_mps=[sign*.8*v/norm for v in delta],goal='Init_RaisedNorth' if sign>0 else 'Init_MainSouth'))
    for index,g in enumerate(state['goals']):smoke.append(dict(estimated_id='smoke_flat_'+str(index),surface=g['surface'],position_m=g['position'],velocity_mps=[0,0,0] if index%2 else [0,0,.7],goal=None))
    smoke_cache=os.environ.get('BUND_INIT_SMOKE_REPORT')
    if smoke_cache:
        cached=json.load(open(smoke_cache));report['smoke']=cached['smoke'];report['smoke_evidence_reused_from']=smoke_cache
        report['InjectionSmoke_initialization']=cached['InjectionSmoke_initialization']
    else:
        sim=create_run('InjectionSmoke');checks,released,aa=inject(sim,smoke)
        report['smoke']=dict(requested=len(smoke),checks=checks,release_checks=released,pass_position=all(c['position_error_m']<.002 for c in checks),pass_velocity=all(c['velocity_error_mps']<.002 for c in checks),pass_surface=all(c['expected_surface']==c['actual_surface'] for c in checks))
        sim.stop();del sim;sim=None
    persist()
    if not all(report['smoke'][k] for k in ['pass_position','pass_velocity','pass_surface']):raise RuntimeError('Controlled state injection smoke checks failed')
    sim=create_run('PlatformEstimated');rows=ensemble['samples'][0]['agents'];checks,released,aa=inject(sim,rows)
    controlled_t=checks[0]['controlled_local_time_s']
    report['estimated']=dict(requested=len(rows),checks=checks,release_checks=released,controlled_frame_local_s=controlled_t,controlled_frame_global_s=state['issue_time_s'],first_free_frame_global_s=state['issue_time_s']+.2,canonicalization_note='Native walkable projection recorded separately; strict injection errors compare against this legal native target, not raw visual-mesh height.')
    frames=[]
    for i in range(150):
        t=sim.get_clock().get_current_second();records=[]
        for a in sim.get_all_agents():records.append(dict(id=a.get_id(),position=xyz(a.get_position()),velocity=xyz(a.get_velocity()),surface=names.get(str(a.get_current_floor_id()),'?')))
        frames.append(dict(local_time_s=t,global_time_s=state['issue_time_s']+t-controlled_t,agents=records))
        sim.step()
    sim.stop();del sim;sim=None
    json.dump(frames,open(os.path.join(OUT,'initialized_prediction.json'),'w'),indent=2)
    p.get_simulation_runs()[-1].connect(os.path.join(OUT,'PlatformEstimated.mmdb'));p.save(os.path.join(OUT,'platform_initialized_replay.mm'));preserve_source_objects(os.path.join(OUT,'platform_initialized_replay.mm'))
    report.update(success=all(c['position_error_m']<.002 and c['velocity_error_mps']<.002 and c['expected_surface']==c['actual_surface'] for c in checks),phase='complete',forecast_window_s=30,forecast_is_development_only=True)
except Exception:report.update(phase='failed',error=traceback.format_exc())
finally:
    if sim:del sim
    if p:p.close()
    persist()
print('PLATFORM_INJECTION',report['success'],report.get('error',''),flush=True)
