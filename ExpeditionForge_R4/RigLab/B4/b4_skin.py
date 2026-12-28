"""SH cabin flight suit and separate armor. Linear skinning uses the game's bind matrices in Blender space."""
from b4_space import *
import source as ref
m=ref.m
BONES=ref.NAMES;REST=np.asarray([ref.RIG[x]for x in BONES]);PAR=ref.PARENTS
GROUPS=['A_Spacesuit','SH_Cover','SM_PS_Yoke','SM_PS_Crown']
def zone(n):
    for k,match in [('hand',('hand','thumb','index','middle','ring','pinky')),('upper',('clavicle','upperarm')),('fore',('lowerarm',)),('thigh',('thigh',)),('calf',('calf',)),('boot',('foot','ball'))]:
        if n.startswith(match):return k+n[-2:]
    return 'trunk'
def datafile(k):
    d=np.load(R/'Study'/(k+'.npz'))
    assert list(d['bones'])==BONES
    v,g,w,t=d['v'],d['g'],d['w'],d['t']
    b=g[np.arange(len(g)),w.argmax(1)]
    if k.startswith('SM_PS_'):z=np.full(len(b),k.split('_')[-1])
    else:z=np.array([zone(n)for n in BONES])[b]
    return v,g,w,t,b,z
class Skin:
    def __init__(self,parts=GROUPS,pitch=0.,zones=None,digits=False):
        vv=[];gg=[];ww=[];zz=[];ii=[];bb=[];tri=[];base=0
        for j,name in enumerate(parts):
            v,g,w,t,b,z=datafile(name)
            if zones:
                keep=np.isin(z,zones)
                v,g,w,b,z=[a[keep]for a in (v,g,w,b,z)]
            if pitch and len(v):
                # Keep one vertex per cell and per digit joint along narrow finger seams.
                grid=np.round(v/float(pitch)).astype('i8')+2500
                code=(grid[:,0]*6000+grid[:,1])*6000+grid[:,2]
                if digits:code=code*128+b
                _,keep=np.unique(code,return_index=True)
                v,g,w,b,z=[a[keep]for a in (v,g,w,b,z)]
            if not pitch and not zones:tri.append(t+base)
            vv.append(v);gg.append(g);ww.append(w);zz.append(z);bb.append(b)
            ii.append(np.full(len(v),j,'i'));base+=len(v)
        self.v,self.g,self.w,self.z,self.part,self.b=[np.concatenate(x)for x in (vv,gg,ww,zz,ii,bb)]
        self.t=np.concatenate(tri)if tri else None
        self.layers=[]
        for j in range(self.w.shape[1]):
            i=np.flatnonzero(self.w[:,j]>.000001)
            g=self.g[i,j].astype('i')
            self.layers.append((i,g,self.w[i,j,None],(self.v[i]-REST[g]).astype('f')))
        self.index={k:np.flatnonzero(self.z==k)for k in np.unique(self.z)}
        self.project=np.asarray([BONES[k]for k in self.b])
    def matrices(self,T,U):
        v=np.zeros(self.v.shape,dtype='f')
        for i,g,w,c in self.layers:
            if len(i):v[i]+=(np.einsum('ijk,ik->ij',U[g],c)+T[g])*w
        return v
    def pose(self,p):
        T,U=components(p)
        return self.matrices(T,U)
    def groups(self,v):return {k:v[i]for k,i in self.index.items()}
def components(p):
    return np.asarray([p.pos[n]for n in BONES],dtype='f'),np.asarray([p.orient[n]for n in BONES],dtype='f')
@functools.cache
def sampled(pitch=.012,parts=tuple(GROUPS),zones=(),digits=False):return Skin(parts,pitch,zones,digits)
def draw(p,parts=GROUPS):
    colors=['#82b1bf','#368eaa','#51ca73','#79d1fb']
    for i,k in enumerate(parts):
        group=sampled(0.,(k,))
        yield k,colors[i%len(colors)],group.pose(p)
def start(hip=(0.,-.117,.168),lean=4.7,pitch=0.,roll=0.,yaw=0.,look=0.):
    p=m.Pose(*m.SAMPLES)
    p.core(np.array(hip),m.rad(lean),roll=m.rad(roll),yaw=m.rad(yaw),pitch=m.rad(pitch),look=m.rad(look))
    return p
def legs(p,x=.165,y=-.602,z=-.266,angle=-6.,turn=4.,pole=.126):
    for n,h in m.SIDE.items():
        p.leg(n,np.array([h*x,y,z]),m.RX(m.rad(angle))@m.RZ(m.rad(h*turn)),pole=np.array([h*pole,-1.,1.]))
def support(p,x=.35,y=-.197,z=.392,pitch=1.,spread=0.,roll=0.,reach=.18,lift=.12,pole=(.78,.13,-1.),opening=.76):
    for n,h in m.SIDE.items():
        g=m.RZ(m.rad(h*spread))@m.RY(m.rad(h*roll))@m.down_frame(n,m.rad(pitch))
        q=m.phalanges(m.barq,opening)
        p.arm(n,np.array([h*x,y,z]),g,q,pole=[pole[0]*h,*pole[1:]],reaching=reach,raise_arm=lift)
def baseline():
    p=start();legs(p);support(p);return p.finish()
def posepart(p):
    print('errors',p.err,'bend L',p.info.get('wrist_bend_l'))
    for n in ('pelvis','spine_01','spine_02','spine_03','neck_01','head','eye','thigh_l','calf_l','foot_l','upperarm_l','lowerarm_l','hand_l','middle_03_l'):
        pt=np.array(p.info['eye']) if n=='eye' else p.pos[n]
        print(n,np.round(pt*SWAP*100,2))
if __name__=='__main__':posepart(baseline())

