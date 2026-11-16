"""User-saved MassMotion viewpoints take precedence over automatic placement."""
import json,math
from pathlib import Path

def apply_camera_overrides(root,cameras):
    path=Path(root)/'config/reference_camera_overrides.json'
    if not path.exists():return cameras
    config=json.loads(path.read_text(encoding='utf8'));overrides=config['cameras']
    names={c['name'] for c in cameras}
    if names!=set(overrides):raise ValueError('Manual camera set differs from generated camera set')
    stale=['capture_roi_projection_pixels','roi_frustum_check_passed','visible_ground_footprint_world_xz','target_intersection_world_xz','geometric_target_visible_fraction','upper_landing_distance_m','mount_height_above_reference_platform_m','mount_height_above_surface_m','mount_height_above_support_surface_m','pitch_down_deg','orientation_mode','platform_tangent_xz','horizontal_view_direction_xz','angle_from_platform_cross_deg']
    for camera in cameras:
        row=overrides[camera['name']]
        changed=any(camera.get(key)!=row[key] for key in ['eye','target','up','vertical_fov_deg'])
        for key in ['eye','target','up','vertical_fov_deg','native_viewpoint','source_bookmark']:camera[key]=row[key]
        for key in stale:
            if changed and key in camera:camera[key]=None
        direction=[b-a for a,b in zip(camera['eye'],camera['target'])];length=math.sqrt(sum(v*v for v in direction))
        if length<=0 or not 0<camera['vertical_fov_deg']<180:raise ValueError('Invalid manual camera '+camera['name'])
        camera.update(pose_source='user_saved_massmotion_viewpoint',pose_source_sha256=config['source_sha256'],target_basis='User-saved viewpoint; automatic framing superseded',coverage_note='Coverage must be recomputed for this manually edited pose.',yaw_from_positive_z_deg=math.degrees(math.atan2(direction[0],direction[2])),pitch_from_horizontal_deg=math.degrees(math.asin(direction[1]/length)))
    return cameras
