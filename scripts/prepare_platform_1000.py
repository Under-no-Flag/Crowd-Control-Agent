"""Fixed dense reference design; no detector results used in placements."""
import json,sys
from pathlib import Path
import numpy as np
from shapely.geometry import Point
from platform_geometry import Geometry
root=Path(__file__).resolve().parents[1];out=root/'artifacts/platform_1000';out.mkdir(exist_ok=True)
g=Geometry();cam=next(c for c in json.loads((root/'config/camera_calibration_4k.json').read_text())['cameras'] if c['camera_id']=='02_platform34')
R=np.array(cam['world_mm_to_opencv_R']);t=np.array(cam['world_mm_to_opencv_t_m']);K=np.array(cam['K_pixels']);rng=np.random.default_rng(20261112)
agents=[]
for name,count in [('MainPlatform',600),('Platform34Raised',400)]:
    safe=g.polygons[name].buffer(-.35);candidates=[]
    for z in np.arange(-185,-105,.65):
        for x in np.arange(48,100,.65):
            if not safe.contains(Point(x,z)):continue
            hit=g.on_surface(name,x,z)
            if hit is None:continue
            p=hit[0];q=K@(R@(p+[0,1.515,0])+t);uv=q[:2]/q[2]
            if q[2]>0 and 150<uv[0]<3690 and 150<uv[1]<2010:candidates.append(p.tolist())
    assert len(candidates)>=count
    for i in rng.permutation(len(candidates))[:count]:
        north=bool(rng.integers(2));goal=('Dense_Main' if name=='MainPlatform' else 'Dense_Raised')+('North' if north else 'South')
        # One fifth cross between levels; this is reference demand, never estimator input.
        if rng.random()<.2:goal=goal.replace('Main','TMP').replace('Raised','Main').replace('TMP','Raised')
        agents.append(dict(surface=name,position=candidates[i],goal=goal))
goals=[dict(name='Dense_MainNorth',position=g.point('MainPlatform',67,-60)),dict(name='Dense_MainSouth',position=g.point('MainPlatform',85,-240)),dict(name='Dense_RaisedNorth',position=g.point('Platform34Raised',52,-80)),dict(name='Dense_RaisedSouth',position=g.point('Platform34Raised',78,-207))]
cfg=dict(seed=20261112,count=1000,frame_rate=5,reference_start_global_s=65,reference_end_global_s=120,camera=dict(name='02_platform34',eye=cam['position_world_mm_m'],target=cam['look_at_world_mm_m'],start=70,duration=20),goals=goals,agents=agents,source_project='E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm',description='1000 actual native agents, 600 main platform + 400 raised platform; 0.65m placement grid in initial camera frustum; bidirectional and 20 percent cross-level demand')
(out/'reference_design.json').write_text(json.dumps(cfg,indent=2));print('DENSE_REFERENCE_DESIGN',len(agents))
