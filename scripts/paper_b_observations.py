"""Camera projection and causal, privacy-limited synthetic observation contract."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np


def axes(camera):
    f=np.asarray(camera['target'])-np.asarray(camera['eye']);f=f/np.linalg.norm(f)
    right=np.cross(f,np.asarray(camera['up']));right=right/np.linalg.norm(right)
    return f,right,np.cross(right,f)


def project(camera,points):
    points=np.asarray(points,dtype=float);f,r,u=axes(camera);rel=points-np.asarray(camera['eye'])
    depth=rel@f;w,h=camera['resolution'];focal=h/(2*np.tan(np.deg2rad(camera['vertical_fov_deg']/2)))
    safe=np.where(abs(depth)<1e-12,1e-12,depth)
    pixels=np.column_stack((w/2+(rel@r)*focal/safe,h/2-(rel@u)*focal/safe))
    inside=(depth>=.05)&(depth<=12000)&(pixels[:,0]>=0)&(pixels[:,0]<=w)&(pixels[:,1]>=0)&(pixels[:,1]<=h)
    return pixels,inside


def history_signature(rows,t0,history_s):
    """Exact numerical source identity, including IDs and the information window."""
    data=np.asarray([[r['t'],r['native_id'],*r['p']] for r in rows],dtype='<f8')
    h=hashlib.sha256(data.tobytes());h.update(repr((t0,history_s)).encode())
    return h.hexdigest()

def history_rows(path,t0,history_s):
    """One extra causal frame supplies backward differences at the window start."""
    rows=[]
    with Path(path).open(newline='') as stream:
        for row in csv.DictReader(stream):
            t=float(row['time_s'])
            if t>t0+1e-7:break
            if t<t0-history_s-1-1e-7 or abs(t-round(t))>1e-7:continue
            rows.append(dict(t=t,native_id=int(row['agent_id']),p=[float(row[k]) for k in ['x_m','y_m','z_m']]))
    if not rows or rows[-1]['t']!=t0:raise ValueError('Incomplete history or missing exact cutoff')
    return rows


def publish(cameras,rows,t0,history_s,visible):
    """visible(camera,points) returns visibility including static scene ray tests."""
    if any(r['t']>t0 or r['t']<t0-history_s-1 for r in rows):raise ValueError('Observation source outside causal window')
    if any(rows[i]['t']>rows[i+1]['t'] for i in range(len(rows)-1)):raise ValueError('Unsorted observation source')
    points=np.asarray([r['p'] for r in rows]);records=[];diagnostics=[]
    if points.ndim!=2 or points.shape[1]!=3 or not np.isfinite(points).all():raise ValueError('Invalid positions')
    for cam in cameras:
        mask=visible(cam,points);previous={};track_counter=0
        for index in np.flatnonzero(mask):
            row=rows[int(index)];t=row['t'];aid=row['native_id'];old=previous.get(aid)
            # A new track after any gap, including native identity crossing a blind spot.
            consecutive=old is not None and abs(t-old[0]-1)<1e-7
            if not consecutive:track_counter+=1
            track=old[2] if consecutive else str(track_counter)
            velocity=(points[index]-old[1]).tolist() if consecutive else None
            previous[aid]=(t,points[index],track)
            if t<t0-history_s:continue
            records.append(dict(camera_id=cam['name'],track_id=track,observed_at=t,available_at=t,
                                position_m=row['p'],velocity_mps=velocity))
        diagnostics.append(dict(camera_id=cam['name'],visible_samples=int(mask.sum()),tracks=track_counter))
    return dict(schema_version=1,source='reference_state_masked',observation_model='static_occlusion',
                coordinate_system='MassMotion metres; Y up',state_time=t0,issue_time=t0,history_s=history_s,
                camera_ids=[c['name'] for c in cameras],sample_hz=1,position_error_model='ideal noiseless world foot point',
                dynamic_pedestrian_occlusion=False,velocity_method='backward difference of consecutive camera-local samples',
                global_identity_published=False,diagnostics=diagnostics,records=records)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def self_check(cameras):
    checks=[]
    for c in cameras:
        f,r,u=axes(c);eye=np.asarray(c['eye']);w,h=c['resolution']
        pixel,inside=project(c,[eye+10*f,eye-10*f,eye+10*f+100*r])
        checks.append(dict(camera_id=c['name'],center_error_px=float(np.linalg.norm(pixel[0]-[w/2,h/2])),
                           center_inside=bool(inside[0]),behind_outside=not bool(inside[1]),side_outside=not bool(inside[2])))
    if not all(c['center_error_px']<1e-6 and c['center_inside'] and c['behind_outside'] and c['side_outside'] for c in checks):raise AssertionError('Projection contract failed')
    return checks
