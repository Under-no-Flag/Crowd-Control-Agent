"""Static-only ownership, surface-area quadrature and head visibility support."""
import json,math,os
from pathlib import Path
import numpy as np
import OpenEXR,Imath
from shapely import contains_xy
from shapely.geometry import box
from platform_geometry import Geometry
ROOT=Path(__file__).resolve().parents[1]
def hybrid_output():
    return Path(os.environ.get('HYBRID_OUTPUT_DIR',str(ROOT/'artifacts/platform_hybrid')))
class HybridGeometry:
    def __init__(self):
        self.cfg=json.loads((ROOT/'config/platform_hybrid.json').read_text());self.g=Geometry()
        self.cam=next(c for c in json.loads((ROOT/'config/camera_calibration_4k.json').read_text())['cameras'] if c['camera_id']==self.cfg['camera_id'])
        self.R=np.array(self.cam['world_mm_to_opencv_R']);self.t=np.array(self.cam['world_mm_to_opencv_t_m']);self.K=np.array(self.cam['K_pixels'])
        f=OpenEXR.InputFile(str(ROOT/'artifacts/platform_1000/blender/02_platform34_environment.exr'));self.depth=np.frombuffer(f.channel('ViewLayer.Depth.Z',Imath.PixelType(Imath.PixelType.FLOAT)),dtype=np.float32).reshape(2160,3840);f.close()
        self.xe=self.cfg['image_x_edges'];self.ye=self.cfg['image_y_edges']
    def project(self,p):
        q=self.R@(np.array(p)+[0,self.cfg['head_anchor_m'],0])+self.t;uv=self.K@q
        return uv[:2]/uv[2],q[2]
    def owner_pixel(self,uv):
        u,v=uv;col=int(np.searchsorted(self.xe,u,side='right')-1);row=int(np.searchsorted(self.ye,v,side='right')-1)
        return f'roi_{row}_{col}' if 0<=col<len(self.xe)-1 and 0<=row<len(self.ye)-1 else None
    def owner(self,p):
        uv,z=self.project(p);return self.owner_pixel(uv) if z>0 else None
    def visible(self,p):
        uv,z=self.project(p);u,v=np.floor(uv).astype(int)
        return bool(z>0 and 0<=u<3840 and 0<=v<2160 and z<=self.depth[v,u]+self.cfg['static_depth_tolerance_m'])
    def build_support(self):
        regions={f'roi_{r}_{c}':dict(id=f'roi_{r}_{c}',area_m2=0.,cells=[],static_occluded_area_m2=0.,multi_surface_joint_count=True) for r in range(len(self.ye)-1) for c in range(len(self.xe)-1)}
        step=self.cfg['support_grid_m'];xx,zz=np.meshgrid(np.arange(35,100,step),np.arange(-190,-90,step));xx=xx.ravel();zz=zz.ravel()
        for name,poly in self.g.polygons.items():
            keep=contains_xy(poly,xx,zz);x,z=xx[keep],zz[keep]
            approximate_y=float(np.median(self.g.tri[self.g.surface_ids[name],:,1]));P=np.column_stack([x,np.full_like(x,approximate_y+self.cfg['head_anchor_m']),z]);Q=P@self.R.T+self.t;U=Q@self.K.T;uv=U[:,:2]/U[:,2:]
            keep=(Q[:,2]>0)&(uv[:,0]>1)&(uv[:,0]<3839)&(uv[:,1]>1)&(uv[:,1]<2159)
            for x,z in zip(x[keep],z[keep]):
                hit=self.g.on_surface(name,x,z)
                if hit is None:continue
                p,tri=hit;rid=self.owner(p)
                if rid is None:continue
                # Shared upper landings have one physical area and one owner.
                if name.startswith('Stair'):
                    raised=self.g.on_surface('Platform34Raised',x,z)
                    if raised is not None and abs(raised[0][1]-p[1])<1e-5:continue
                n=self.g.normals[tri];factor=float(np.linalg.norm(n)/abs(n[1])) if abs(n[1])>1e-8 else 0
                area=poly.intersection(box(x-step/2,z-step/2,x+step/2,z+step/2)).area*factor
                if not self.visible(p):regions[rid]['static_occluded_area_m2']+=area;continue
                regions[rid]['area_m2']+=area;regions[rid]['cells'].append(dict(surface=name,centre=p.tolist(),area_m2=area,half_width=step/2))
        return regions
if __name__=='__main__':
    h=HybridGeometry();out=hybrid_output();out.mkdir(parents=True,exist_ok=True);regions=h.build_support();(out/'region_support.json').write_text(json.dumps(regions))
    print('STATIC_SUPPORT',[(k,round(v['area_m2'],2),len(v['cells']),round(v['static_occluded_area_m2'],2)) for k,v in regions.items()])
