"""Freeze provisional research areas and surface sampling for camera coverage."""
import argparse
import json
from pathlib import Path
import numpy as np
from shapely.geometry import shape,mapping,box,Point
import matplotlib.tri as mtri

ROOT=Path(__file__).resolve().parents[1]
def main(base):
    data=json.loads((ROOT/'config/geometry/bund_behavior_layout.json').read_text(encoding='utf8'))
    floors={f['name']:f for f in data['network']['floors']}
    high7=data['portals'][data['events']['channel_7']['high']]['position']
    high10=data['portals'][data['events']['channel_10']['high']]['position']
    low7=data['portals'][data['events']['channel_7']['low']]['position']
    areas=[dict(id='R_platform_7_10',floor='MainPlatform',geometry=mapping(shape(floors['MainPlatform']['polygon']).intersection(box(-10000,high7[2]-10,10000,high10[2]+10))),definition='MainPlatform clipped at channel-7/10 upper anchor Z with 10m margins'),
           dict(id='Q_channel_7_lower',floor='LowerPromenade',geometry=mapping(shape(floors['LowerPromenade']['polygon']).intersection(Point(low7[0],low7[2]).buffer(25))),definition='LowerPromenade within 25m of channel-7 lower anchor; physical occupancy, not all occupants are queued')]
    for a in areas:a['area_m2']=shape(a['geometry']).area
    points=[];issues=[]
    for name,f in floors.items():
        polygon=shape(f['polygon']);v=np.asarray(f['vertices']);faces=np.asarray(f['faces'])
        # Geometrically duplicate vertices are welded for triangulation lookup.
        xz,inverse=np.unique(v[:,[0,2]],axis=0,return_inverse=True)
        triangles=inverse[faces];valid=np.array([len(set(t))==3 for t in triangles]);triangles=triangles[valid]
        heights=np.array([np.median(v[inverse==i,1]) for i in range(len(xz))])
        try:
            # Native meshes can contain duplicates; keep one copy of each triangle.
            _,unique=np.unique(np.sort(triangles,axis=1),axis=0,return_index=True);triangles=triangles[unique]
            tri=mtri.Triangulation(xz[:,0],xz[:,1],triangles=triangles)
            interpolate=mtri.LinearTriInterpolator(tri,heights)
            xmin,zmin,xmax,zmax=polygon.bounds
            for x in np.arange(xmin+1,xmax,2):
                for z in np.arange(zmin+1,zmax,2):
                    if not polygon.contains(Point(x,z)):continue
                    y=interpolate(x,z)
                    if np.ma.is_masked(y):continue
                    points.append(dict(floor=name,p=[float(x),float(y),float(z)]))
        except Exception as e:issues.append(dict(floor=name,error=str(e)))
    out=base/'geometry';out.mkdir(parents=True,exist_ok=True)
    (out/'research_areas.json').write_text(json.dumps(dict(status='provisional research regions, not A-Q',areas=areas,anchors=dict(high7=high7,high10=high10,low7=low7)),indent=2),encoding='utf8')
    (out/'coverage_samples.json').write_text(json.dumps(dict(grid_spacing_m=2,points=points,issues=issues)),encoding='utf8')
    print('COVERAGE_SAMPLES',len(points),'issues',issues,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--experiment',required=True,type=Path);args=parser.parse_args();main(args.experiment.resolve())
