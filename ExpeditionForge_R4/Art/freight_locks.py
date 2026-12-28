"""Removable hardware over the story freight cases. Authored in original mesh space (cm)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import hardkit as hk
from hardkit import *
from mathutils.bvhtree import BVHTree
hk.G=WORK/'Data/Locks'
hk.F=WORK/'Art/Foundry'
hk.G.mkdir(parents=True,exist_ok=True)
assert WORK.parent.name=='B5_Foundry'
def chart(which):
    row,k=which
    h=.5 if row==0 else .25
    return k*.25+.00195,(1.,.5,.25)[row]-.00391,.25-.00390,h-.00782
hk.atlas=chart
def build(which):
    m=Model('FreightLock'+str(which))
    b=m.box
    def strip(p,right,up,what):m.plaque(p,right,up,what,'PS_Ink')
    for j in (-1,1):
        # A replaceable gasket carrier with swaged rivets at the rear.
        for i in (-1,1):
            b((109.12*j,105.7*i,107.5),(.98,17.6,38.8),'steel',.37)
            b((109.69*j,105.7*i,107.5),(.34,14.6,35.7),'matte',.16)
            b((110.*j,105.7*i,107.5),(.52,12.4,22.4),'carbon',.19)
            b((110.67*j,105.7*i,110.),(1.84,8.9,16.4),'steel',.73)
            b((111.74*j,105.7*i,109.5),(.61,6.17,14.27),'smoke',.27)
            for z in (98.1,116.):m.cyl((111.7*j,105.7*i,z),'y',1.24,11.,'edge',14,.22)
            b((112.7*j,105.7*i,105.7),(1.32,7.7,16.9),'slate',.57)
            b((113.5*j,105.7*i,101.4),(.61,7.6,3.1),'orange',.19)
            for z in (92.,123.5):
                for t in (-1,1):m.bolt((109.92*j,105.7*i+t*4.5,z),'x',1.03,'edge')
            # End casting and the paired lock indicator slots.
            b((97*i,118.13*j,108.),(14.9,1.44,39.),'slate',.64)
            b((97*i,119.*j,108.),(11.,.5,33.),'steel',.19)
            for z in (95.,121.):m.bolt((97*i,119.35*j,z),'y',1.6,'edge')
            for z in (105.,110.):b((97*i,119.39*j,z),(9.4,.48,1.89),'grip',.22)
            b((97*i,119.7*j,110.),(6.8,.3,.68),'warning',.1)
            # Rubber step blocks at pallet slots and pale restraint witness.
            b((69*i,117.32*j,13.),(26.7,3.5,15.),'grip',1.28)
            b((69*i,119.22*j,13.),(22.74,.62,11.),'matte',.27)
            b((69*i,119.69*j,13.),(17.51,.69,6.9),'carbon',.28)
            b((69*i,120.17*j,13.),(14.81,.41,4.69),'black',.17)
            for z in (37.,53.):
                b((108.65*j,107.*i,z),(.92,14.7,1.93),'steel',.39)
                m.bolt((109.25*j,107.*i,z),'x',1.55,'edge')
        # Small metal batch and maintenance plates facing both aisles.
        b((110.72*j,66.8*j,43.),(1.19,32.,18.2),'char',.42)
        strip((111.42*j,66.8*j,43.),(0,-30*j,0),(0,0,15),(2,which))
        b((110.78*j,-58.6*j,96.),(1.4,38.7,42.3),'grip',.52)
        b((111.73*j,-58.6*j,96.),(.63,37.9,41.1),'steel',.28)
        strip((112.14*j,-58.6*j,95.1),(0,-34*j,0),(0,0,34),(0,which))
        b((112.2*j,-58.6*j,113.),(.47,36.7,3.47),'matte',.22)
        for n in (-1.,1.):m.bolt((112.49*j,(-58.6+n*15.)*j,113.),'x',.93,'edge')
        b((109.45*j,3.4*j,32.4),(2.68,23.,12.35),'smoke',.37)
        strip((110.91*j,3.4*j,32.4),(0,-21*j,0),(0,0,10.5),(1,2))
        # Separate label and hinge flange on the short end.
        b((-35.*j,123.44*j,38.9),(31.8,1.67,16.3),'carbon',.55)
        strip((-35.*j,124.35*j,38.9),(29*j,0,0),(0,0,14.5),(1,1 if which==0 or j<0 else 3))
        for i in (-1.,1.):
            b((47.5*i,123.48*j,118.),(21.,2.,8.),'steel',.47)
            b((47.5*i,124.61*j,118.),(12.6,.75,5.7),'char',.23)
            for dx in (-8.,8.):m.bolt((47.5*i+dx,124.72*j,118.),'y',1.23,'edge')
    name=m.commit()
    o=np.load(hk.G/(name+'.npz'));t=o['t'];p=o['v'][t];n=o['n']
    # Dominant face projection and vertex cavity. Trace in centimetre-scale geometry.
    base=np.load(WORK.parents[1]/'ExpeditionForge_R4/Data/Geo/SM_PS_Locker.npz')
    tr=BVHTree.FromPolygons(np.concatenate((o['v'],base['v'])),np.concatenate((t,base['t']+len(o['v']))),all_triangles=True)
    d=np.argmax(np.abs(n.mean(axis=1)),axis=1)
    uv=np.empty((*t.shape,2),'f')
    for k,(h,w)in enumerate([(1,2),(0,2),(0,1)]):
        sel=d==k;uv[sel]=p[sel][:,:,[h,w]]*2.17
    h=np.linspace(.126,.941,10)
    rays=[C((math.cos(i*2.4)*math.sqrt(1-z*z),math.sin(i*2.4)*math.sqrt(1-z*z),z))for i,z in enumerate(h)]
    uc=np.zeros_like(uv);uc[:,:,0]=(o['m'][:,None]+.5)/32.
    cache={}
    for i,tri in enumerate(t):
        for j,vert in enumerate(tri):
            u=C(n[i,j]);key=(int(vert),tuple(round(v,2)for v in u))
            if key not in cache:
                src=C(p[i,j])+u*.00049
                rot=frame(u)
                ranges=[tr.ray_cast(src,rot@v,.054)[3]for v in rays]
                shade=sum(1-s/.054 for s in ranges if s is not None)/len(ranges)
                cache[key]=max(.08,.955-1.08*shade)
            uc[i,j,1]=cache[key]
    np.savez(hk.G/('AO_'+name+'.npz'),uv=uv,uc=uc.reshape(-1,2))
    return name
export([build(i)for i in range(4)])
