"""Prepare partial polygon views in the same local coordinates as the scene."""
import hashlib
import json
import math

import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, Polygon, mapping, shape
from shapely.ops import transform

from prepare_channel_connections import HeightField
from reference_cameras import camera_axes


def ground_footprint(eye, target, fov, resolution, height):
    forward, right, up = camera_axes(eye, target)
    tv = math.tan(math.radians(fov/2))
    th = tv*resolution[0]/resolution[1]
    corners = []
    for x,y in [(-1,1),(1,1),(1,-1),(-1,-1)]:
        ray = forward+right*x*th+up*y*tv
        if ray[1] >= 0:
            raise ValueError('Polygon camera has an unbounded ground footprint')
        point = np.asarray(eye)+(height-eye[1])/ray[1]*ray
        corners.append([float(point[0]),float(point[2])])
    return Polygon(corners)


def build_region_cameras(root, network):
    setup_path = root/'config/reference_region_camera_setup.json'
    setup = json.loads(setup_path.read_text(encoding='utf-8'))
    source_path = root/setup['source_geojson']
    source = json.loads(source_path.read_text(encoding='utf-8-sig'))
    if source.get('type') != 'FeatureCollection' or not setup['partial_coverage_allowed']:
        raise ValueError('Expected GeoJSON and explicit partial coverage policy')
    transformer = Transformer.from_crs(setup['source_crs'],setup['projected_crs'],always_xy=True)
    def local(x,y,z=None):
        e,n = transformer.transform(x,y)
        return np.asarray(e)-setup['local_origin_easting_m'],setup['local_origin_northing_m']-np.asarray(n)
    floors = {r['name']:shape(r['polygon']) for r in network['floors']}
    heights = {r['name']:HeightField(np.asarray(r['vertices'])[r['faces']]) for r in network['floors']}
    region_polygons=[transform(local,shape(f['geometry'])) for f in source['features']
                     if (f.get('geometry') or {}).get('type') in ['Polygon','MultiPolygon']
                     and f.get('properties',{}).get('visibility') is not False]
    centres=np.array([[g.centroid.x,g.centroid.y] for g in region_polygons])
    if len(centres)<2:raise ValueError('Mixed directions require at least two regional anchors')
    cameras = []
    excluded = []
    for index, feature in enumerate(source['features'],1):
        kind = (feature.get('geometry') or {}).get('type')
        if kind not in ['Polygon','MultiPolygon'] or feature.get('properties',{}).get('visibility') is False:
            excluded.append(dict(source_feature_index_1based=index,reason='hidden polygon' if kind in ['Polygon','MultiPolygon'] else 'context point'))
            continue
        polygon = transform(local,shape(feature['geometry']))
        if not polygon.is_valid or polygon.is_empty:
            raise ValueError('Invalid target polygon at source feature '+str(index))
        available = [(polygon.intersection(g),name) for name,g in floors.items()]
        walkable,floor = max(available,key=lambda item:item[0].area)
        if walkable.area < polygon.area*.5:
            raise ValueError('Target polygon is not substantially on the walkable network: '+str(index))
        focus = walkable.representative_point()
        cx,cz = focus.x,focus.y
        height = heights[floor](cx,cz)
        region_id=len(cameras)+1
        name=f'region_{region_id:02d}'
        modes=setup['orientation_mode_by_region']
        mode=modes[name]
        # Regional centroids follow the platform curve; rectangle long sides
        # can instead point across the platform at broad turning areas.
        j=region_id-1
        tangent=centres[min(j+1,len(centres)-1)]-centres[max(0,j-1)]
        tangent=tangent/np.linalg.norm(tangent)
        if tangent[1]<0:tangent=-tangent
        normal=np.array([tangent[1],-tangent[0]])
        if mode=='cross_platform':
            angle=0.
        elif mode=='oblique_platform':
            angle=math.radians(setup['oblique_angle_from_cross_deg'])
        else:raise ValueError('Unknown regional camera direction: '+str(mode))
        axis=normal*math.cos(angle)+tangent*math.sin(angle)
        mount = setup['mount_height_above_surface_m']
        distance = mount/math.tan(math.radians(setup['pitch_down_deg']))
        eye_xz = np.array([cx,cz])-axis*distance
        supports=[name for name,g in floors.items() if g.buffer(-.02).covers(Point(eye_xz))]
        if not supports:raise ValueError('Camera projection is outside the land-side walkable network: '+str(index))
        support=max(supports,key=lambda name:heights[name](*eye_xz))
        eye = [float(eye_xz[0]),height+mount,float(eye_xz[1])]
        target = [cx,height,cz]
        footprint = ground_footprint(eye,target,setup['vertical_fov_deg'],setup['resolution'],height)
        visible = polygon.intersection(footprint)
        fraction = visible.area/polygon.area
        if fraction < .15 or not footprint.covers(focus):
            raise ValueError('Insufficient target intersection: '+str(index))
        cameras.append(dict(name=f'region_{region_id:02d}',camera_kind='region',region_id=region_id,
                            channel_id=None,native_connection=None,passage_connections=[],
                            eye=eye,target=target,up=[0.,1.,0.],vertical_fov_deg=setup['vertical_fov_deg'],
                            resolution=setup['resolution'],start=setup['clip_start_s'],duration=setup['clip_duration_s'],
                            preview_time_s=setup.get('preview_time_overrides_s',{}).get(f'region_{region_id:02d}',setup['clip_start_s']),
                            source_feature_index_1based=index,source_geojson=setup['source_geojson'],
                            source_crs=setup['source_crs'],target_floor=floor,support_floor=support,
                            mount_height_above_surface_m=mount,pitch_down_deg=setup['pitch_down_deg'],
                            mount_height_above_support_surface_m=eye[1]-heights[support](*eye_xz),
                            orientation_mode=mode,platform_tangent_xz=tangent.tolist(),
                            horizontal_view_direction_xz=axis.tolist(),angle_from_platform_cross_deg=math.degrees(angle),
                            target_polygon_world_xz=mapping(polygon),target_area_m2=polygon.area,
                            visible_ground_footprint_world_xz=mapping(footprint),
                            target_intersection_world_xz=mapping(visible),
                            geometric_target_visible_fraction=fraction,partial_coverage_allowed=True,
                            coverage_note='Ground-plane frustum intersection; occlusion and avatar visibility require native preview inspection. Not an A-Q business zone.'))
    if not cameras:
        raise ValueError('No visible target polygon supplied')
    provenance = dict(setup_file=str(setup_path.relative_to(root)),setup_sha256=hashlib.sha256(setup_path.read_bytes()).hexdigest(),
                      source_geojson=setup['source_geojson'],source_geojson_sha256=hashlib.sha256(source_path.read_bytes()).hexdigest(),
                      added_camera_count=len(cameras),excluded_source_features=excluded,setup=setup)
    return cameras,provenance
