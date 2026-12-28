"""Read-only triangle-pair checks in real component coordinates."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
pin()
assert bpy.app.background
class Shape:
    def __init__(self,k):
        self.k=k
        if k.startswith('Cell'):k='Cell'
        if k.startswith('Ready'):k='Ready'
        data=np.load(TMP/('BG'+k+'.npz'))
        self.v=data['v']*np.array([100.,-100.,100.])
        self.t=data['t'].copy()
        self.x=data['L'];self.slots=data['slots']
        self.p=self.v[self.t].mean(1)
        self.labels={}
    def tree(self,shift=(0.,0.,0.),pitch=0.):
        if pitch:
            p=np.radians(pitch);s=np.sin(p);c=np.cos(p);r=np.array([[c,0,-s],[0,1.,0.],[s,0,c]])
            return BVHTree.FromPolygons((self.v@r.T+shift).tolist(),self.t.tolist(),all_triangles=True)
        return BVHTree.FromPolygons((self.v+shift).tolist(),self.t.tolist(),all_triangles=True)
    def coverage(self,near=.5):
        v=self.v-np.array(ref.EYE);x=v[:,0]
        return (x>near)&(np.abs(v[:,1])<x)&(np.abs(v[:,2])<.5625*x)
def five(v):return np.round(v,4).tolist()
def bounds(v):
    return [five(v.min(0)),five(v.max(0))]
def summary(hits,s):
    if not hits:return {'pairs':0}
    indices=np.unique([a[0]for a in hits]);p=s.p[indices];t=s.t[indices]
    return {'pairs':len(hits),'triangle_count':len(indices),'bounds_cm':bounds(s.v[t].reshape(-1,3)),
        'slot_hits':dict(Counter(str(x)for x in s.slots[s.x[indices]])),
        'regions':sorted([(int(k),v)for k,v in Counter(np.floor(p[:,0]/20.)).items()])}
def inspect():
    S={k:Shape(k)for k in ('Foot','Yaw','Pitch','Cockpit','Slide','Cell','Gloves','Ready','Handles')}
    y=S['Yaw'].tree(-np.asarray(ref.PITCH));f=S['Foot'].tree(-np.asarray(ref.PIVOT))
    c=S['Cockpit'].tree();p=S['Pitch'].tree();g=S['Gloves'].tree();h=S['Handles'].tree()
    w=S['Gloves'];info={'Gloves':summary(g.overlap(c),w),'GlovesAgainstHandles':summary(g.overlap(h),w),'Recoil':{},'Elevation':{},'Magazine':{},'Aperture':[]}
    print('Gloves vs cabin',info['Gloves'],flush=True)
    for j,center in enumerate(ref.CELLS,1):
        for shift in (0.,.5,1.):
            loc=np.asarray(center)+shift*np.asarray(ref.CELL_TRAVEL)
            ct=S['Cell'].tree(loc)
            a=summary(ct.overlap(p),S['Cell'])
            info['Magazine'][str((j,shift))]=a
            print('Mag',j,shift,a,flush=True)
    for travel in (0.,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.):
        k=S['Slide'];st=k.tree((-travel*ref.RECOIL,0.,0.))
        row={}
        for tag,other in [('Pitch',p),('Cabin',c),('Gloves',g),('Handles',h)]:
            row[tag]=summary(st.overlap(other),k)
        info['Recoil'][str(travel)]=row
        print('Recoil',travel,row,flush=True)
        if travel in (0.,1.):
            for drop in (0.,1.,2.,3.,3.5,4.,4.5,5.,6.,7.,8.):
                direction=Vector((1.,0.,-float(np.tan(np.radians(drop))))).normalized()
                q=[]
                for label,tree in [('Slide',st),('Cockpit',c),('Pitch',p),('Gloves',g),('Handles',h)]:
                    pos,normal,index,d=tree.ray_cast(Vector(ref.EYE),direction,2000.)
                    if d is not None:q.append((d,label))
                info['Aperture'].append([travel,drop,min(q)if q else None])
    print('Aperture',info['Aperture'],flush=True)
    for a in range(-24,25,4):
        row={}
        for name in ('Pitch','Cockpit','Slide','Handles'):
            o=S[name];t=o.tree(pitch=a);h=t.overlap(y)
            if name=='Pitch'and h:
                # Only the designed coaxial shear pins overlap the bearing shoulders.
                h=[(j,i)for j,i in h if not (abs(o.p[j][1])>187. and np.hypot(o.p[j][0],o.p[j][2])<115.)]
            row[name]=summary(h,o)
            floor=t.overlap(f)
            if floor:row[name+'_Foot']=summary(floor,o)
        for j,center in enumerate(ref.CELLS,1):
            for e in (0.,1.):
                pos=np.asarray(center)+e*np.asarray(ref.CELL_TRAVEL)
                r=np.radians(a);st,ct=np.sin(r),np.cos(r)
                rotated=np.array([[ct,0,-st],[0,1.,0.],[st,0,ct]])@pos
                t=S['Cell'].tree(rotated,a)
                if t.overlap(y):row['Cell'+str((j,e))]=summary(t.overlap(y),S['Cell'])
        info['Elevation'][str(a)]=row
        print('Pitch',a,row,flush=True)
    save(LOG/'Travel.json',info)
if __name__=='__main__':inspect()
