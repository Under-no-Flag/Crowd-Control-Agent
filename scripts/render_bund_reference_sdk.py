"""Render real MassMotion playback with fixed, documented cameras."""
import os,sys,json,traceback,time
import massmotion_11_0 as mm
ROOT=os.environ.get('BUND_REPO',r'D:\PHDResearch\Crowd-Control-Agent')
sys.path.insert(0,os.path.join(ROOT,'scripts'))
from reference_camera_sdk import camera_viewpoint
cfg=json.load(open(os.path.join(ROOT,'config','bund_reference.json')));out=cfg['output_dir']
report=dict(success=False,phase='opening',clips=[]);p=None;v=None
def persist():json.dump(report,open(os.path.join(out,'render_report.json'),'w'),indent=2)
try:
    p=mm.Project.open(os.path.join(out,'bund_reference.mm'))
    run=p.create_simulation_run('RW_RecordedRun');run.connect(os.path.join(out,'reference.mmdb'))
    for ob in list(p.get_visuals())+list(p.get_cordons()):
        if ob.get_name().startswith(('FN_','FD_','FM_','FC_')):ob.set_visible(False)
    v=mm.View.create_from(p);v.set_resolution(1280,720);v.set_hide_agents_on_hidden_floors(False)
    v.set_animated_avatars_enabled(True);v.set_draw_animated_avatar(True)
    v.set_background_color(mm.Color(.92,.95,.98));v.hide_time()
    for c in cfg['cameras']:
        report.update(phase='rendering',current=c['name']);persist()
        viewpoint=camera_viewpoint(mm,c)
        v.set_viewpoint(viewpoint)
        v.set_playback_time(c['start']);v.refresh()
        v.capture_image(os.path.join(out,c['name']+'_preview.png'))
        options=mm.MovieOptions();options.set_frame_rate(25);options.set_playback_speed(1)
        movie=os.path.join(out,c['name']+'_native.mp4');started=time.time()
        v.record_movie(movie,c['duration'],options)
        report['clips'].append(dict(camera=c,file=movie,vertical_fov_degrees=c.get('vertical_fov_deg',30.0),resolution=[1280,720],video_fps=25,elapsed_seconds=time.time()-started));persist()
    report.update(success=True,phase='complete');persist()
except Exception:report.update(phase='failed',error=traceback.format_exc())
finally:
    if v:v.close()
    if p:p.close()
    # This installed runtime can return 0xC0000005 during renderer teardown;
    # the caller records the real exit code and independently verifies media.
    persist()
print('REFERENCE_RENDER',report['success'],report.get('error',''))
