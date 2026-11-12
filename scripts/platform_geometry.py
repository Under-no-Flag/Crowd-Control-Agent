"""Static walkable geometry only. No reference trajectories or hidden goals."""
import json
from pathlib import Path
import numpy as np
from shapely.geometry import Point,shape
from shapely.ops import nearest_points

class Geometry:
    def __init__(self):
        p=Path('E:/MassMotion/Bund_v2038_20261109/config/network_layout.json')
        net=json.loads(p.read_text(encoding='utf8'))
        self.rows={r['name']:r for r in net['floors']+net['connections'] if r['name'] in ['MainPlatform','Platform34Raised'] or r['name'].startswith('Stair34_')}
        self.polygons={k:shape(r['polygon']) for k,r in self.rows.items()}
        triangles=[];names=[]
        for name,r in self.rows.items():
            v=np.array(r['vertices']);faces=np.array(r['faces']);tri=v[faces]
            triangles.extend(tri);names.extend([name]*len(tri))
        self.tri=np.array(triangles);self.names=np.array(names)
        self.a=self.tri[:,0];self.e1=self.tri[:,1]-self.a;self.e2=self.tri[:,2]-self.a
        self.normals=np.cross(self.e1,self.e2)
        self.surface_ids={n:np.where(self.names==n)[0] for n in self.rows}
        self.buffered={n:p.buffer(.002) for n,p in self.polygons.items()}
        self.det=self.e1[:,0]*self.e2[:,2]-self.e2[:,0]*self.e1[:,2]
    def candidates(self,origin,direction,height):
        a=self.a.copy();a[:,1]+=height
        h=np.cross(np.broadcast_to(direction,self.e2.shape),self.e2);det=np.einsum('ij,ij->i',self.e1,h)
        ok=np.abs(det)>1e-9;inv=np.zeros_like(det);inv[ok]=1/det[ok]
        s=origin-a;u=inv*np.einsum('ij,ij->i',s,h);q=np.cross(s,self.e1)
        v=inv*(q@direction);distance=inv*np.einsum('ij,ij->i',self.e2,q)
        ids=np.where(ok&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(distance>0))[0]
        result=[];seen=set()
        for i in ids:
            p=origin+distance[i]*direction;p[1]-=height;key=(self.names[i],tuple(np.round(p,4)))
            if key in seen:continue
            seen.add(key);result.append((str(self.names[i]),p,int(i)))
        return result
    def on_surface(self,name,x,z):
        if not self.buffered[name].covers(Point(x,z)):return None
        ids=self.surface_ids[name];ids=ids[np.abs(self.det[ids])>=1e-10]
        dx=x-self.a[ids,0];dz=z-self.a[ids,2]
        u=(dx*self.e2[ids,2]-dz*self.e2[ids,0])/self.det[ids]
        v=(self.e1[ids,0]*dz-self.e1[ids,2]*dx)/self.det[ids]
        good=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6))[0]
        if len(good):
            k=good[0];i=ids[k];return self.a[i]+u[k]*self.e1[i]+v[k]*self.e2[i],int(i)
        return None
    def point(self,name,x,z):
        safe=self.polygons[name].buffer(-.6)
        q=nearest_points(Point(x,z),safe)[1];hit=self.on_surface(name,q.x,q.y)
        if hit is None:raise ValueError('No valid goal on '+name)
        return hit[0].tolist()
    def goals(self):
        return [dict(name='Init_MainNorth',surface='MainPlatform',position=self.point('MainPlatform',67,-90)),dict(name='Init_MainSouth',surface='MainPlatform',position=self.point('MainPlatform',85,-220)),dict(name='Init_RaisedNorth',surface='Platform34Raised',position=self.point('Platform34Raised',52,-95)),dict(name='Init_RaisedSouth',surface='Platform34Raised',position=self.point('Platform34Raised',72,-185))]
