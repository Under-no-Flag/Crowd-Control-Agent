"""Georeferenced channel-camera preparation, outside the embedded SDK runtime."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from pyproj import Transformer


def camera_axes(eye, target, up_hint=(0.,1.,0.)):
    forward = np.asarray(target, dtype=float)-np.asarray(eye, dtype=float)
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, up_hint)
    if np.linalg.norm(right) < 1e-8:
        raise ValueError("Camera direction is parallel to the up vector")
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    return forward, right, up


def refresh_manual_camera_diagnostics(cameras):
    """Recompute pose-derived diagnostics; do not force edited views to old ROIs."""
    from shapely.geometry import Polygon, mapping, shape
    for c in cameras:
        if c.get('pose_source')!='user_saved_massmotion_viewpoint':continue
        forward,right,up=camera_axes(c['eye'],c['target'],c['up']);eye=np.asarray(c['eye'])
        width,height=c['resolution'];tv=math.tan(math.radians(c['vertical_fov_deg']/2));th=tv*width/height
        if c.get('capture_roi_world_m'):
            rel=np.asarray(c['capture_roi_world_m'])-eye;depth=rel@forward;fy=height/2/tv
            uv=np.stack([width/2+(rel@right)*fy/depth,height/2-(rel@up)*fy/depth],axis=1)
            c['capture_roi_projection_pixels']=uv.tolist();c['roi_frustum_check_passed']=bool(np.all(depth>0) and np.all(uv>=0) and np.all(uv[:,0]<=width) and np.all(uv[:,1]<=height))
        if c.get('target_polygon_world_xz'):
            corners=[]
            for x,y in [(-1,1),(1,1),(1,-1),(-1,-1)]:
                ray=forward+right*x*th+up*y*tv
                if ray[1]>=0:break
                point=eye+(3.108-eye[1])/ray[1]*ray;corners.append([float(point[0]),float(point[2])])
            if len(corners)==4:
                footprint=Polygon(corners);region=shape(c['target_polygon_world_xz']);intersection=footprint.intersection(region)
                c.update(visible_ground_footprint_world_xz=mapping(footprint),target_intersection_world_xz=mapping(intersection),geometric_target_visible_fraction=float(intersection.area/region.area),coverage_note='Recomputed ground-plane frustum intersection at platform Y=3.108m; occlusion not evaluated.')
            c['mount_height_above_surface_m']=float(eye[1]-3.108);c['pitch_down_deg']=-c['pitch_from_horizontal_deg']
    return cameras


def fit_pose(eye, roi, resolution, limits, margin):
    rays = np.asarray(roi)-eye
    rays /= np.linalg.norm(rays, axis=1)[:, None]
    direction = rays.mean(axis=0)
    direction /= np.linalg.norm(direction)
    focus_distance = float((np.asarray(roi).mean(axis=0)-eye) @ direction)
    target = eye + direction * focus_distance
    forward, right, up = camera_axes(eye, target)
    camera_depth = (np.asarray(roi)-eye) @ forward
    if np.any(camera_depth <= 0):
        raise ValueError("Passage ROI is behind the proposed camera")
    tangent_v = np.max(np.abs(((np.asarray(roi)-eye) @ up)/camera_depth))
    tangent_h = np.max(np.abs(((np.asarray(roi)-eye) @ right)/camera_depth))
    required = math.degrees(2*math.atan(max(tangent_v, tangent_h/(resolution[0]/resolution[1])))) + margin
    fov = max(limits[0], required)
    if fov > limits[1]:
        raise ValueError(f"Required camera FOV {fov:.2f} exceeds configured limit {limits[1]}")
    return target.tolist(), fov


def build_channel_cameras(root: Path, network):
    setup_path = root/'config/reference_camera_setup.json'
    setup = json.loads(setup_path.read_text(encoding='utf-8'))
    source_path = root/setup['source_geojson']
    source = json.loads(source_path.read_text(encoding='utf-8-sig'))
    visual_path = Path(setup['source_visual_inventory'])
    visual_rows = {r['name']:r for r in json.loads(visual_path.read_text(encoding='utf-8-sig'))}
    if source.get('type') != 'FeatureCollection' or setup['source_crs'] != 'EPSG:4326':
        raise ValueError('Expected a WGS84 GeoJSON FeatureCollection')
    channels = setup['channels']
    if [r['channel_id'] for r in channels] != list(range(2, 11)):
        raise ValueError('This setup must contain exactly channels 2..10')
    indices = [r['source_feature_index_1based'] for r in channels]
    if len(indices) != len(set(indices)):
        raise ValueError('A GeoJSON point cannot be assigned twice')
    project = Transformer.from_crs(setup['source_crs'], setup['projected_crs'], always_xy=True)
    connections = {r['name']: r for r in network['connections']}
    cameras = []
    for item in channels:
        feature = source['features'][item['source_feature_index_1based']-1]
        geometry = feature.get('geometry', {})
        if geometry.get('type') != 'Point' or len(geometry['coordinates']) != 2:
            raise ValueError('Expected 2D point; altitude must be explicitly defined in camera setup')
        lon, lat = geometry['coordinates']
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError('Invalid longitude or latitude')
        easting, northing = project.transform(lon, lat)
        eye = np.array([easting-setup['local_origin_easting_m'],
                        setup['reference_platform_height_m']+item.get('mount_height_m', setup['mount_height_above_reference_platform_m']),
                        setup['local_origin_northing_m']-northing])
        roi = []
        connection = connections.get(item['native_connection'])
        anchor_distance = None
        if connection:
            lower, upper = [np.mean(line, axis=0) for line in connection['explicit_goal_lines']]
            anchor_distance = float(np.linalg.norm((eye-upper)[[0, 2]]))
            if anchor_distance > 10:
                raise ValueError(f"Channel {item['channel_id']} point is too far from native upper landing")
            length = np.linalg.norm((lower-upper)[[0, 2]])
            fraction = min(1., setup['passage_capture_length_m']/length)
            upper_line = np.asarray(connection['explicit_goal_lines'][1])
            for offset in [0., fraction]:
                displacement = (lower-upper)*offset
                for edge in upper_line:
                    for h in [0., setup['head_height_m']]:
                        roi.append((edge+displacement+[0., h, 0.]).tolist())
            target_basis = 'native upper landing and first <=12m of passage; ROI includes feet and heads'
        else:
            if not item.get('visual_mesh_names'):
                raise ValueError('A camera without a native connection requires explicit source visual geometry')
            for mesh_name in item['visual_mesh_names']:
                mesh = visual_rows[mesh_name]
                bounds = mesh['bounds']
                x0,x1 = bounds[0]
                z0,z1 = -bounds[1][1],-bounds[1][0]
                if 'visual_roi_clip_world_xz' in item:
                    a,b,c,d = item['visual_roi_clip_world_xz']
                    x0,z0,x1,z1 = max(x0,a),max(z0,b),min(x1,c),min(z1,d)
                if not (x0 < x1 and z0 < z1):
                    raise ValueError('Visual capture clip does not intersect the source mesh bounds')
                for x,z,height in itertools.product([x0,x1],[z0,z1],[bounds[2][0],bounds[2][1]+setup['head_height_m']]):
                    roi.append([x,height,z])
            target_basis = 'source visual step/ramp bounding-box ROI; native traversal connection and flow unverified'
        roi_scope = 'native_upper_segment' if connection else 'source_visual_bounds'
        if item.get('framing_mode') == 'local_passage':
            framing = setup['local_framing']
            focus = np.asarray(item['focus_point_world_m'], dtype=float)
            bearing = (focus-eye)[[0,2]]
            bearing /= np.linalg.norm(bearing)
            pitch_down = item.get('pitch_down_deg', framing['pitch_down_deg'])
            if not (0 < pitch_down < 90 and focus[1] < eye[1]):
                raise ValueError('Local close-up requires a downward camera and lower focus point')
            horizontal_distance = (eye[1]-focus[1])/math.tan(math.radians(pitch_down))
            target = [eye[0]+bearing[0]*horizontal_distance,focus[1],eye[2]+bearing[1]*horizontal_distance]
            fov = framing['vertical_fov_deg']
            side = np.array([-bearing[1],0.,bearing[0]])
            along = np.array([bearing[0],0.,bearing[1]])
            roi = [(np.asarray(target)+side*s+along*a+[0.,h,0.]).tolist()
                   for s,a,h in itertools.product([-framing['half_width_m'],framing['half_width_m']],
                                                   [-framing['half_length_m'],framing['half_length_m']],
                                                   [-setup['head_height_m']/2,setup['head_height_m']/2])]
            target_basis = 'local passage window at channel-4-style pitch/FOV; not full-channel coverage'
            roi_scope = 'local_passage_window'
        else:
            target, fov = fit_pose(eye, roi, setup['resolution'], setup['vertical_fov_limits_deg'], setup['fov_margin_deg'])
        if 'target_world_m' in item:
            target = item['target_world_m']
        fov = item.get('vertical_fov_deg', fov)
        if not setup['vertical_fov_limits_deg'][0] <= fov <= setup['vertical_fov_limits_deg'][1]:
            raise ValueError('Camera FOV override is out of range')
        forward, right, up = camera_axes(eye, target)
        relative = np.asarray(roi)-eye
        depth = relative @ forward
        if np.any(depth <= 0):
            raise ValueError('Camera override puts ROI behind camera')
        fy = .5*setup['resolution'][1]/math.tan(math.radians(fov/2))
        uv = np.stack([setup['resolution'][0]/2+(relative@right)*fy/depth,
                       setup['resolution'][1]/2-(relative@up)*fy/depth], axis=1)
        roi_inside = bool(np.all(uv >= 0) and np.all(uv[:,0] <= setup['resolution'][0]) and np.all(uv[:,1] <= setup['resolution'][1]))
        if not roi_inside:
            raise ValueError(f"Channel {item['channel_id']} ROI does not fit the selected camera")
        cameras.append(dict(name=f"channel_{item['channel_id']:02d}", channel_id=item['channel_id'],
                            eye=eye.tolist(), target=target, up=[0.,1.,0.], vertical_fov_deg=fov,
                            resolution=setup['resolution'], start=setup['clip_start_s'], duration=setup['clip_duration_s'],
                            source_feature_index_1based=item['source_feature_index_1based'],
                            source_lon_lat=[lon,lat], source_crs=setup['source_crs'],
                            projected_easting_northing_m=[easting,northing],
                            native_connection=item['native_connection'], upper_landing_distance_m=anchor_distance,
                            passage_connections=network.get('channel_passages',{}).get(str(item['channel_id']),{}).get('connections',[]),
                            source_visual_meshes=item.get('visual_mesh_names',[]),
                            visual_roi_clip_world_xz=item.get('visual_roi_clip_world_xz'),
                            target_basis=target_basis, capture_roi_world_m=roi,
                            capture_roi_scope=roi_scope,
                            capture_roi_projection_pixels=uv.tolist(), roi_frustum_check_passed=roi_inside,
                            yaw_from_positive_z_deg=math.degrees(math.atan2(forward[0],forward[2])),
                            pitch_from_horizontal_deg=math.degrees(math.asin(forward[1])),
                            mount_height_above_reference_platform_m=float(eye[1]-setup['reference_platform_height_m'])))
    provenance = dict(setup_file=str(setup_path.relative_to(root)),
                      setup_sha256=hashlib.sha256(setup_path.read_bytes()).hexdigest(),
                      source_geojson=setup['source_geojson'],
                      source_geojson_sha256=hashlib.sha256(source_path.read_bytes()).hexdigest(),
                      source_visual_inventory=str(visual_path), source_visual_inventory_sha256=hashlib.sha256(visual_path.read_bytes()).hexdigest(),
                      total_source_points=len(source['features']), used_feature_indices_1based=indices,
                      unused_feature_indices_1based=[i for i in range(1,len(source['features'])+1) if i not in indices],
                      mapping_basis=setup['mapping_basis'], setup=setup)
    if (root/'config/reference_region_camera_setup.json').exists():
        from reference_region_cameras import build_region_cameras
        region_cameras,region_provenance=build_region_cameras(root,network)
        cameras.extend(region_cameras)
        provenance['region_cameras']=region_provenance
    from reference_camera_overrides import apply_camera_overrides
    cameras=apply_camera_overrides(root,cameras)
    cameras=refresh_manual_camera_diagnostics(cameras)
    if any(c.get('pose_source')=='user_saved_massmotion_viewpoint' for c in cameras):
        provenance['manual_override_file']='config/reference_camera_overrides.json'
        provenance['effective_pose_policy']='Manual saved viewpoints override automatic pose and framing diagnostics'
    return cameras, provenance
