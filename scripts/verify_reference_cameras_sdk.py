"""Open persisted bookmarks and capture native preview frames, without a new run."""
import json
import os
import hashlib
import traceback
import massmotion_11_0 as mm

ROOT = os.environ.get('BUND_REPO', r'D:\PHDResearch\Crowd-Control-Agent')
cfg = json.load(open(os.path.join(ROOT,'config','bund_reference.json')))
out = os.environ.get('BUND_CAMERA_CHECK_DIR',os.path.join(cfg['output_dir'],'camera_checks'))
os.makedirs(out,exist_ok=True)
project_path = os.environ.get('BUND_CAMERA_PROJECT',os.path.join(cfg['output_dir'],'bund_reference.mm'))
database_path = os.environ.get('BUND_CAMERA_DATABASE',os.path.join(cfg['output_dir'],'reference.mmdb'))
report = dict(success=False,project=project_path,new_simulation_run=False,
              playback_database=database_path,cameras=[],
              configuration_sha256=hashlib.sha256(open(os.path.join(ROOT,'config','bund_reference.json'),'rb').read()).hexdigest())
p = v = None
def persist():
    json.dump(report,open(os.path.join(out,'camera_verification.json'),'w'),indent=2)
def xyz(v):
    return [v.get_x(),v.get_y(),v.get_z()]
try:
    p=mm.Project.open(project_path)
    run=p.create_simulation_run('RW_CameraCheck_ExistingPlayback')
    run.connect(database_path)
    bookmarks={b.get_name():b for b in p.get_bookmarks()}
    actual=sorted(n for n in bookmarks if n.startswith('RW_camera_'))
    expected=sorted('RW_camera_'+c['name'] for c in cfg['cameras'])
    if actual!=expected:
        raise RuntimeError('Persisted reference-camera bookmark set mismatch')
    for ob in list(p.get_visuals())+list(p.get_cordons()):
        if ob.get_name().startswith(('FN_','FD_','FM_','FC_')):
            ob.set_visible(False)
    v=mm.View.create_from(p)
    v.set_resolution(1280,720)
    v.set_hide_agents_on_hidden_floors(False)
    v.set_animated_avatars_enabled(True)
    v.set_draw_animated_avatar(True)
    v.set_background_color(mm.Color(.92,.95,.98))
    v.hide_time()
    selected=[c for c in cfg['cameras'] if c['name'].startswith(os.environ.get('BUND_CAMERA_NAME_PREFIX',''))]
    if not selected:raise RuntimeError('No cameras match the preview selection')
    for camera in selected:
        bookmark=bookmarks['RW_camera_'+camera['name']]
        viewpoint=bookmark.get_viewpoint()
        eye=xyz(viewpoint.get_eye_point())
        center=xyz(viewpoint.get_center_point())
        if max(abs(a-b) for a,b in zip(eye,camera['eye']))>1e-6:
            raise RuntimeError('Persisted camera eye mismatch')
        if max(abs(a-b) for a,b in zip(center,camera['target']))>1e-6:
            raise RuntimeError('Persisted camera target mismatch')
        if not bookmark.get_apply_viewpoint():
            raise RuntimeError('Bookmark does not apply viewpoint')
        v.set_viewpoint(viewpoint)
        preview_time=camera.get('preview_time_s',camera['start'])
        v.set_playback_time(preview_time)
        v.refresh()
        filename=camera['name']+'_preview.png'
        v.capture_image(os.path.join(out,filename))
        report['cameras'].append(dict(name=camera['name'],channel_id=camera.get('channel_id'),region_id=camera.get('region_id'),bookmark=bookmark.get_name(),
                                      eye=eye,target=center,preview=filename,
                                      vertical_fov_deg=camera['vertical_fov_deg'],
                                      native_connection=camera['native_connection'],
                                      passage_connections=camera.get('passage_connections',[]),
                                      reused_playback_time_s=preview_time))
        persist()
    report.update(success=True,bookmarks_reopened=True,bookmark_count=len(expected),captured_camera_count=len(selected))
    persist()
except Exception:
    report['error']=traceback.format_exc()
finally:
    if v:v.close()
    if p:p.close()
    persist()
print('CAMERA_CHECK',report['success'],report.get('error',''))
