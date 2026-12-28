"""Find line-of-sight obstructions during EVA ingress, under exact engine transforms."""
from pathlib import Path
import sys,bpy,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from phase_check import *
from bastion_plan import MOUNT,RECOVERY,REACH
pin()
def rot(p,y):
    a,b=np.radians([p,y]);si,sj=np.sin([a,b]);ci,cj=np.cos([a,b])
    return np.array([[ci*cj,-sj,-si*cj],[ci*sj,cj,-si*sj],[si,0,ci]])
def basis():
    trees={};original={}
    for k in ('Foot','Yaw','Pitch','Cockpit','Handles','Slide','Cell','Gloves'):
        sh=Shape(k);trees[k]=sh.tree();original[k]=sh
    return trees,original
def slide(t,pa,yaw,back,alta=False):
    O=np.asarray(MOUNT);M=np.asarray(ref.PIVOT);F=np.asarray(ref.YAW)
    L=rot(0.,yaw);R=rot(pa,yaw)
    start=t-O;turn=(start-F)@L;p=(start-M)@R
    ans={'Foot':start,'Yaw':turn,'Pitch':p,'Cockpit':p,'Handles':p,'Slide':p}
    for j,cp in enumerate(ref.CELLS):
        ans['Cell'+str(j)]=p-cp
    return ans
def around(trees,p,q0,t0):
    near=1.e3;hits=[]
    for k,x in p.items():
        tree=trees['Cell'if k.startswith('Cell')else k]
        v=x-q0[k];l=np.linalg.norm(v)
        if l<1.e-8:continue
        hit=tree.ray_cast(Vector(q0[k]),Vector(v/l),l)
        if hit[2]is not None:hits.append((k,hit[2],t0))
        n=tree.find_nearest(Vector(x),20.)
        near=min(near,n[3]if n[3]is not None else 20.)
    return near,hits
if __name__=='__main__':
    trees,S=basis();yaw0=S['Yaw'].tree(-np.asarray(ref.PITCH))
    for a in (-24.,0.,24.):
        h0=S['Pitch'].tree(pitch=a).overlap(yaw0)
        q=[i for j,i in h0 if not(abs(S['Pitch'].p[j][1])>187. and np.hypot(S['Pitch'].p[j][0],S['Pitch'].p[j][2])<115.)]
        if q:print('obstacle in yaw at pitch',a,bounds(S['Yaw'].p[q]),np.round(S['Yaw'].p[q[0]],2),flush=True)
    start=np.array(RECOVERY)+[0.,0.,70.4]
    pivot=np.array(MOUNT)+ref.PIVOT
    handles=[None,[843.,617.,1256.],[1003.,722.,1451.],[1160.,701.,1520.],[1190.,814.,1520.]]
    for h in handles:
        for a,b in ((0.,0.),(2.5,-19.44),(4.1,10.6),(-.97,-2.),(24.,55.),(-24.,-55.),(-24.,55.),(24.,-55.)):
            eye=pivot+rot(a,b)@ref.EYE
            res=[];near=20.
            for t in np.linspace(0.,1.,97):
                xyz=start*(1.-t)+eye*t if h is None else (1.-t)**2*start+2.*t*(1.-t)*np.asarray(h)+t*t*eye
                z=slide(xyz,a,b,False)
                if t>0:
                    d,s=around(trees,z,prev,t);near=min(d,near);res+=s
                prev=z
            print('move',h,a,b,'min',round(near,1),'hits',len(res),[(f'{k}@{x:.2f}')for k,j,x in res[:4]],flush=True)
