"""Native stills of the busiest physical queues and platform-return channel."""
import os,json,csv,collections,traceback
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
out=os.path.join(ROOT,'artifacts/bund_behavior/mixed_controls');target=os.path.join(out,'previews');os.makedirs(target,exist_ok=True)
cfg=json.load(open(os.path.join(ROOT,'config/bund_behavior.json')));layout=json.load(open(os.path.join(ROOT,cfg['geometry_layout']),encoding='utf8'))
counts=collections.Counter()
with open(os.path.join(out,'trajectories.csv'),newline='') as stream:
    for r in csv.DictReader(stream):
        if r['queue']:counts[(r['queue'],float(r['time_s']))]+=1
        if r['floor'].startswith('BC_Ramp10_'):counts[('channel10',float(r['time_s']))]+=1
report=dict(success=False,new_simulation=False,frames=[]);p=v=None
def persist():json.dump(report,open(os.path.join(target,'preview_report.json'),'w'),indent=2)
try:
    p=mm.Project.open(os.path.join(out,'bund_behavior_replay.mm'));run=p.create_simulation_run('BehaviorStillPlayback');run.connect(os.path.join(out,'behavior.mmdb'))
    for ob in list(p.get_visuals())+list(p.get_cordons()):
        if ob.get_name().startswith(('FN_','FD_','FM_','FC_')):ob.set_visible(False)
    v=mm.View.create_from(p);v.set_resolution(1440,900);v.set_hide_agents_on_hidden_floors(False);v.set_animated_avatars_enabled(True);v.set_draw_animated_avatar(True);v.set_background_color(mm.Color(.94,.96,.98));v.hide_time()
    for name in ['henan','zhongshan','channel10']:
        time_s=max((key[1] for key in counts if key[0]==name),key=lambda t:counts[(name,t)])
        if name=='channel10':vp=p.get_bookmark('RW_camera_channel_10').get_viewpoint()
        else:
            points=[layout['portals'][r['portal']]['position'] for r in layout['queue_sets'][name]];x=sum(p[0] for p in points)/4;z=sum(p[2] for p in points)/4
            vp=mm.Viewpoint(mm.Vec3d(x,110,z+.5),mm.Vec3d(x,-1.04,z),mm.Vec3d(0,0,-1));vp.set_vertical_fov(30)
        v.set_viewpoint(vp);v.set_playback_time(time_s);v.refresh();filename=name+'.png';v.capture_image(os.path.join(target,filename))
        report['frames'].append(dict(name=name,time_s=time_s,population=counts[(name,time_s)],filename=filename));persist()
    report['success']=True;persist()
except Exception:report['error']=traceback.format_exc();persist()
finally:
    if v:v.close()
    if p:p.close()
print('BEHAVIOR_PREVIEWS',report['success'],report.get('error',''))
