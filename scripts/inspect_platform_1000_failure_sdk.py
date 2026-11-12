"""Read failed native first frame without rerunning the simulation."""
import os,json
import massmotion_11_0 as mm
root=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent');out=os.path.join(root,'artifacts','platform_1000','initializer');p=None;db=None
try:
    p=mm.Project.open(r'E:\MassMotion\Bund_v2038_20261109\bund_v2038.mm');names={str(o.get_id()):o.get_name() for o in p.get_objects()};db=mm.Database.open(os.path.join(out,'PlatformEstimated.mmdb'))
    state=json.load(open(os.path.join(out,'state_ensemble.json')))['samples'][0]['agents'];rows={1001+i:a for i,a in enumerate(state)};result=[]
    for data in db.get_frame_data(db.get_last_frame()):
        aid=data.get_agent_id();actual=names.get(str(db.get_agent_current_floor(aid,db.get_last_frame())),'?');expected=rows[aid]['surface']
        if actual!=expected:result.append(dict(native_id=aid,estimated_id=rows[aid]['estimated_id'],expected=expected,actual=actual,input_position=rows[aid]['position_m'],native_position=[data.get_position().get_x(),data.get_position().get_y(),data.get_position().get_z()]))
    json.dump(dict(frame=db.get_last_frame(),mismatches=result),open(os.path.join(out,'failed_surface_diagnostic.json'),'w'),indent=2)
finally:
    if db:db.close()
    if p:p.close()
