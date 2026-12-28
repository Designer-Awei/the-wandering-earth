"""Absolute contact-driven pose sampling for the existing A fit. In metres, -Y forward, Z up."""
from pathlib import Path
import numpy as np, json,math,sys
from grasp import P, RX, RY, RZ, chain, basis, norm, digits
I=np.eye(3)
X,Y,Z=I.copy()
vr=np.array
rad=math.radians
def sat(x):return min(1.,max(0.,x))
def s(x):
    t=sat(x)
    return t*t*(3.-2.*t)
def ease(t,a,b):return s((t-a)/(b-a))
def smooth(t,keys):
    if t<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:return x+(y-x)*ease(t,a,b)
    return keys[-1][1]
def rot_axis(axis,angle):
    x,y,z=norm(axis)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+math.sin(angle)*K+(1.-math.cos(angle))*(K@K)
def swing(v,w):
    a,b=norm(v),norm(w)
    c=np.cross(a,b)
    if k:=np.linalg.norm(c):
        if k>1.e-8:return rot_axis(c,math.atan2(k,float(a@b)))
    if a@b>=0:return I.copy()
    return rot_axis(np.cross(a,I[np.argmin(abs(a))]),math.pi)
def radial(a,b):return norm(b-a*(b@a))
def align(x0,y0,x1,y1):
    def frame(a,b):
        e=norm(a);f=radial(e,b)
        return np.stack([e,f,np.cross(e,f)],axis=1)
    return frame(x1,y1)@frame(x0,y0).T
def amount(A,B,q):
    C=B@A.T
    k=vr([C[2,1]-C[1,2],C[0,2]-C[2,0],C[1,0]-C[0,1]])*.5
    if np.linalg.norm(k)<1.e-8:return A
    return rot_axis(k,math.atan2(np.linalg.norm(k),(np.trace(C)-1)*.5)*q)@A
def point2(a,b,la,lb,pole):
    length=np.linalg.norm(a-b)
    d=max(abs(la-lb)+.0005,min(la+lb-.001,length))
    fore=norm(b-a)
    side=radial(fore,pole)
    h=(la**2-lb**2+d*d)/(2*d)
    return a+fore*h+side*math.sqrt(max(0.,la*la-h*h)),a+fore*d,length-d
def read(n):
    return np.array(json.loads((P/'QA'/(n+'.json')).read_text())['params'])
rimq=read('rim')
barq=read('handle')
def opening(q,u):
    u=sat(u)
    a=q.copy()
    a[:16]*=1.-.90*u
    a[16:21]=q[16:21]*(1-u)+np.array([4,82,-4,-6,9])*u
    a[23]+=40.*u+70.*u*u
    return a
SIDE={'l':1.,'r':-1.}
def mirror(side):return np.diag((SIDE[side],1.,1.))
def grip_frame(side,tilt=0):
    return RX(tilt)@np.stack([-Y,Z,-SIDE[side]*X],1)
def down_frame(side,tilt=.19):
    return RX(tilt)@np.stack([-Y,-SIDE[side]*X,-Z],1)
def relaxed(q,amp=.22):
    k=q.copy()
    k[:16]*=amp
    k[16:21]*=amp*.55
    return k
def spin_degrees(t):
    return smooth(t,[(1,0.),(12,0.),(42,34.),(51,34.),(76,0.),(82,0.),(109,-34.),(117,-34.),(145,0.),(151,0.)])
WHEEL_C=vr([0.,-.560,.912])
WHEEL_A=rad(10)
WHEEL_R=.206
WHEEL_T=.020
def wheel(angle):
    # At the front of the vehicle the driver looks towards world -Y.
    D=RX(WHEEL_A)@RY(angle)
    return D
def seat():return vr([0.,0.,.524])
def flow(t,keys):
    """Shape-preserving Hermite curves. Smooth across passes without slowing at each intermediate key."""
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    def slope(i):
        if i==0 or i==len(keys)-1:return 0.
        a,x=keys[i-1];b,y=keys[i];c,z=keys[i+1]
        dx=(y-x)/(b-a);dy=(z-y)/(c-b)
        if dx*dy<=0:return 0.
        l=2*(c-b)+b-a;r=c-b+2*(b-a)
        return (l+r)/(l/dx+r/dy)
    for i,((a,x),(b,y)) in enumerate(zip(keys,keys[1:])):
        if t<=b:
            d=b-a;u=(t-a)/d
            return x+(y-x)*s(u)+u*(1-u)*d*((1-u)*slope(i)-u*slope(i+1))
def bump(t,a,b,c):return ease(t,a,b)*(1.-ease(t,b,c))
def arch(t,a,b):
    u=sat((t-a)/(b-a))
    return (4*u*(1.-u))**2
def phalanges(q,v,phase=1.):
    """Ring and little finger follow the index. A thumb pocket stays clear until the end of closure."""
    q=q.copy()
    v=sat(v);f=4.*v*(1.-v)
    for i,k in enumerate([-.084,-.019,.063,.118]):
        a=sat(v+phase*k*f*f)
        for j in (1,2,3):
            u=sat(a+phase*(j-2)*.021*f*f)
            q[i*4+j]*=1.-.90*u
        q[i*4]*=1.-.84*a
    thumb=sat(v+.086*f)
    q[16:21]=q[16:21]*(1.-thumb)+vr([4.,82.,-4.,-6.,9.])*thumb
    q[23]+=40.*v+70.*v*v
    return q
def thumbroll(q,a,rim=False):
    q=q.copy()
    # Refined from the skinned thumb's measured contact area, not a slide off the grip.
    v=vr([-8.2007,7.6176,-12.2379,-12.1329,-.0273]) if rim else vr([-6.7841,3.337,-3.594,-6.72,1.567])
    q[16:21]+=v*sat(a)
    return q
def loose(q,n,t,side):
    a=relaxed(q,n)
    phase=1.13*SIDE[side]
    for i in range(4):
        fr=math.sin((t-2*i)*.133+phase)
        a[4*i+1:4*i+4]+=np.array([1.8,2.38,1.1])*fr+np.array([1.42,1.73,.36])*(i-1.)
        a[4*i]+=(3.6,1.28,-1.39,-3.25)[i]+math.sin(t*.094+i+phase)*.43
    a[17]+=1.5+3.3*math.cos(t*.105+phase)
    return a
def plant(p,side,foot,angle=0.,turn=0.,pole=None):
    # Rotate around the ball while the heel is airborne, in metres.
    R0=RZ(turn);R=R0@RX(angle)
    toe=vr([0.,-.22,-.118])
    p.leg(side,foot+(R0-R)@toe,R,pole)
class Pose:
    def __init__(self,b,parents):
        self.b=b;self.parents=parents
        self.orient={};self.pos={};self.err={};self.info={}
        self.basis=basis(b)
        self.seq=list(b)
    def set(self,n,D=None,pos=None):
        p=self.parents[n]
        if p and p not in self.pos:self.set(p)
        d=self.orient[p] if p else I
        self.orient[n]=D if D is not None else d
        self.pos[n]=pos if pos is not None else (self.pos[p]+d@(self.b[n]-self.b[p]) if p else self.b[n])
    def core(self,hip,lean,yaw=0,roll=0,pitch=0,look=0,root=None):
        if root is None: root=np.zeros(3)
        self.set('root',I,root)
        self.set('pelvis',RX(lean*.19)@RY(roll*.15),hip)
        for n,wgt in [('spine_01',.46),('spine_02',.74),('spine_03',1.)]:
            self.set(n,RZ(yaw*wgt)@RX(lean*wgt)@RY(roll*wgt))
        self.set('neck_01',RZ(.5*(yaw+look))@RX(.5*(lean+pitch))@RY(roll*.75))
        self.set('head',RZ(look)@RX(pitch)@RY(roll*.6))
        self.info['eye']=(self.pos['head']+self.orient['head']@vr([0.,-.107,.059])).tolist()
    def shoulder(self,side,forward=.16,lift=.09):
        # Moderate protraction, the rotation is shared over the shoulder girdle.
        h=SIDE[side]
        self.set('clavicle_'+side,self.orient['spine_03']@RZ(-h*forward)@RY(h*lift))
    def arm(self,side,W,G,q,pole=None,raise_arm=.1,reaching=.15,follow=0.):
        h=SIDE[side];b=self.b
        self.shoulder(side,reaching,raise_arm)
        suffix='_'+side
        u='upperarm'+suffix;v='lowerarm'+suffix;t='hand'+suffix
        self.set(u);A=self.pos[u]
        upper=b[v]-b[u];lower=b[t]-b[v]
        L1,L2=np.linalg.norm(upper),np.linalg.norm(lower)
        pole=np.array([h*.62,.18,-1.]) if pole is None else np.array(pole)
        B,C,err=point2(A,W,L1,L2,pole)
        self.err[t]=float(err)
        start=swing(upper,B-A)
        ori=align(upper,lower,B-A,C-B)
        arm=amount(start,ori,.82)
        elbow=align(lower,upper,C-B,B-A)
        # Transport the original wrist basis to the target. Preserve elbow roll separately.
        if follow:
            G=amount(I,swing(G[:,0],C-B),follow)@G
        palm0=mirror(side)@self.basis
        palm=G@palm0.T
        wrist=swing(palm@lower,C-B)@palm
        self.set(u,arm)
        self.set('upperarm_twist_01'+suffix,amount(start,arm,.58))
        self.set(v,amount(elbow,wrist,.46))
        self.set('lowerarm_twist_01'+suffix,amount(elbow,wrist,.86))
        self.set(t,palm)
        if side=='r':
            self.set('upperarm_ik_r',arm)
            self.set('lowerarm_ik_r',self.orient[v])
        for n,R in chain(q).items():self.set(n+suffix,G@R@palm0.T)
        self.info['wrist'+suffix]=self.pos[t].tolist()
        self.info['wrist_bend'+suffix]=float(math.degrees(math.acos(np.clip(norm(C-B)@G[:,0],-1,1))))
        self.info['grip'+suffix]=(self.pos[t]+G@q[21:24]*.001).tolist()
        self.info['basis'+suffix]=G.tolist()
    def hold(self,side,center,G,q,**kw):
        self.arm(side,center-G@q[21:24]*.001,G,q,**kw)
    def leg(self,side,target,sole=I,pole=None):
        h=SIDE[side];sfx='_'+side
        u='thigh'+sfx;v='calf'+sfx;t='foot'+sfx
        self.set(u);A=self.pos[u]
        upper,lower=self.b[v]-self.b[u],self.b[t]-self.b[v]
        if pole is None:pole=np.array([h*.19,-1.,0.])
        B,C,err=point2(A,target,np.linalg.norm(upper),np.linalg.norm(lower),pole)
        self.err[t]=float(err)
        arm=align(upper,X,B-A,X)
        shin=align(lower,X,C-B,X)
        self.set(u,arm)
        self.set('thigh_twist_01'+sfx,arm)
        self.set(v,shin)
        self.set('calf_twist_01'+sfx,shin)
        self.set(t,sole)
        self.set('foot_ik'+sfx,sole,self.pos[t])
        self.set('knee_pt'+sfx,I,self.pos[v]-Y*.44)
    def finish(self):
        for n in self.seq:
            if n not in self.pos:self.set(n)
        return self

def ice(p,t,manual=None):
    ang=rad(spin_degrees(t) if manual is None else manual)
    free=manual is None
    u=ang/rad(34.)
    lead=(spin_degrees(t+5.)/34.) if free else u
    trail=(spin_degrees(t-3.)/34.) if free else u
    air=math.sin((t-1)*math.tau/150.) if free else 0.
    torque=abs(lead-trail)
    hip=seat()+vr([-.008*trail,-.006*abs(u),.0013*air])
    p.core(hip,rad(3.1+1.3*torque+.44*air+.83*u*u),yaw=rad(-3.85*u-1.57*(lead-trail)),roll=rad(-2.1*trail-.52*air),pitch=rad(2.6+1.03*torque+.37*air),look=rad(-9.4*lead-1.55*trail))
    D=wheel(ang);p.info['wheel']=D.tolist();p.info['wheel_degrees']=math.degrees(ang)
    for side,h in SIDE.items():
        center=WHEEL_C+D@vr([WHEEL_R*h,0.,0.])
        G=D@grip_frame(side)
        load=max(0.,h*u)
        settle=.24*bump(t,51,64,84) if side=='l' and free else .19*bump(t,25,39,58) if free else 0.
        q=thumbroll(rimq,.74*load+settle,True)
        p.hold(side,center,G,q,pole=[h*(.492+.113*load+.043*torque),.24-.088*h*trail,-1.],reaching=.20-.113*h*lead+.013*torque,raise_arm=.069+.123*h*u+.032*torque+.009*air)
        foot=np.array([h*.173,-.562+.018*h,.147])
        p.leg(side,foot,RX(rad(-9-3*h))@RZ(h*.07),pole=np.array([h*.20,-1.,1.]))
    return p.finish()
def posespec():
    b={k:np.asarray(v)for k,v in json.loads((P/'QA/A_bind.json').read_text()).items()}
    data=np.load(P/'QA/A_rest.npz')
    parents=dict(zip(data['names'],data['parents']))
    return b,parents
def deform(p,d,mask=None):
    n=list(d['names'])
    mat=np.array([p.orient[k] for k in n]);pos=np.array([p.pos[k] for k in n])
    off=pos-(mat@d['bones'][:,:,None]).squeeze(-1)
    V=d['verts'];W=d['weights']
    if mask is not None:V=V[mask];W=W[mask]
    return (W@mat.reshape(len(n),9)).reshape(-1,3,3).__matmul__(V[:,:,None]).squeeze(-1)+W@off
if __name__=='__main__':
    from grasp import signed
    d=dict(np.load(P/'QA/A_rest.npz'))
    for t in (1,20,43,105):
        p=ice(Pose(*posespec()),t)
        pt=deform(p,d)
        rot=np.array(p.info['wheel'])
        x=(pt-WHEEL_C)@rot
        dst=1000*(np.sqrt((np.hypot(x[:,0],x[:,2])-WHEEL_R)**2+x[:,1]**2)-WHEEL_T)
        print(t,'reach',np.round(list(p.err.values()),4),'wrist',np.round([p.info['wrist_bend_l'],p.info['wrist_bend_r']],1),'closest',np.round([min(dst[x[:,0]>0]),min(dst[x[:,0]<0])],3))
        print('elbow',p.pos['lowerarm_l'].round(3),'hand',p.pos['hand_l'].round(3),'hip',p.pos['pelvis'].round(3),'knee',p.pos['calf_l'].round(3))

COR_REST=vr([-.201,-.407,1.242])
COR_PRESS=vr([-.201,-.466,1.109])
COR_BRACE=vr([.258,-.372,1.234])
def lerp(a,b,f):return a+(b-a)*f
def raildef(c,ax,L,r=.020):return [np.array(c).tolist(),int(ax),float(L),float(r)]
def cor(p,t,cancel=None):
    # Unlock, close, press, remain loaded, open. Return spring is intentionally delayed.
    if cancel is None:
        load=ease(t,39,76)
        close=ease(t,10,34)
        release=ease(t,88,106)
        recoil=ease(t,102,135)
        retract=ease(t,102,138)
        lead=1.-ease(t,1,17)
    else:
        load,progress=cancel
        close=1.;lead=0.
        release=ease(progress,0,18)
        recoil=ease(progress,14,47)
        retract=ease(progress,14,50)
    duty=load*(1.-recoil)
    handdrive=load*(1.-.95*retract)
    height=sat(1.-close+release)
    C=lerp(COR_REST,COR_PRESS,duty)
    f=(t-1)/30.
    body_sway=0. if cancel else .0031*math.sin(2.6*f)
    anticipate=0. if cancel else bump(t,20,33,53)
    brake=0. if cancel else bump(t,64,77,89)
    arc=math.sin(math.pi*release)**2
    rebound=bump(retract,.12,.51,1.)
    exhale=0. if cancel else .47*math.sin(2.6*f)
    hip=vr([-.022*handdrive-.009*anticipate+.007*rebound,-.004-.029*handdrive-.01*anticipate,.944-.037*handdrive+body_sway+.005*anticipate-.006*brake])
    p.core(hip,rad(4.95+6.*handdrive+1.8*anticipate+.98*brake-1.2*rebound+exhale),yaw=rad(4.45*handdrive-3.*lead+2.28*brake-2.*rebound),roll=rad(3.1*handdrive+.96*anticipate-.69*rebound),pitch=rad(11.4-8.1*retract+lead*3.4+2.17*anticipate-.77*brake+exhale),look=rad(-7.+7.6*retract-4.8*anticipate+1.88*brake))
    p.hold('l',COR_BRACE,grip_frame('l',0.),thumbroll(barq,.55*handdrive+.18*anticipate),pole=[.63+.087*handdrive,.15,-1.],reaching=.15-.031*handdrive,raise_arm=.021+.026*handdrive)
    # Continue to track the moving handle while fingers clear the back edge.
    G=down_frame('r',-.055+.17*duty)
    q=phalanges(barq,height)
    W=C-G@q[21:24]*.001
    W+=vr([-.053*lead,.024*lead,.005*lead])
    post=ease(retract,.04,1)
    W+=vr([-.099*retract-.035*rebound,.13*retract,-.078*retract+.013*rebound])
    G=RX(-.57*post-.38*lead-.18*height)@G@RX(-.39*post-.14*lead)
    q[:21]=lerp(q[:21],loose(barq,.26,t if cancel is None else progress+88,'r')[:21],max(lead,post))
    p.arm('r',W,G,q,pole=[-.73-.11*arc+.05*brake,.15-.046*retract,-1.],reaching=.225+.04*handdrive+.023*anticipate,raise_arm=-.032+.018*rebound)
    for side,h in SIDE.items():
        foot=p.b['foot_'+side].copy()+vr([h*.006,.061*h,0.])
        p.leg(side,foot+Z*.00047,I)
    p.info.update(pressure=float(duty),handle=C.tolist(),free_right=float(release),rails={'Lever_01':raildef(C,0,.257),'Rail_01':raildef(COR_BRACE,2,.355)})
    return p.finish()
LFT_POST=vr([.470,-.408,1.31])
LFT_RUN=1.61
def lift_offset(t):
    # Smooth transitions into a ballistic segment, a short controlled braking phase and a return of load.
    x=flow(t,[(1,0.),(43,0.),(52,.065),(67,.394),(84,.765),(95,.959),(102,1.),(151,1.)])
    z=flow(t,[(1,0.),(38,0.),(48,.054),(64,.242),(83,.343),(99,.328),(106,.308),(119,.117),(125,0.),(151,0.)])
    return vr([0.,-LFT_RUN*x,z])
def lft(p,t):
    root=lift_offset(t)
    launch=ease(t,35,55)
    release=ease(t,33,51)
    drift=ease(t,48,81)
    dock=ease(t,100,129)
    catch=ease(t,89,103)
    flt=flow(t,[(1,0.),(36,0.),(45,.215),(59,.888),(75,1.),(97,.738),(103,.56),(113,.321),(125,.024),(133,0.)])
    crouch=flow(t,[(1,.046),(20,.115),(29,.107),(43,.031),(54,.018),(100,.021),(111,.026),(121,.047),(129,.139),(139,.057),(146,.032),(151,.036)])
    lean=flow(t,[(1,4.),(25,11.),(42,6.),(62,22.),(78,28.),(95,12.),(103,7.),(114,9.),(131,14.),(146,4.8),(151,5.2)])
    look=rad(flow(t,[(1,13.),(14,8.),(30,-3.),(42,-12.),(63,-8.),(93,-15.),(110,-12.),(134,-8.),(149,1.),(151,1.)]))
    down=flow(t,[(1,7.),(18,11.),(37,-2.),(49,-6.),(84,-4.),(99,0.),(111,6.),(132,13.),(151,4.)])
    bank=flow(t,[(1,-1.),(23,-4.1),(48,3.2),(66,7.4),(93,1.1),(102,-3.8),(122,-1.),(132,1.7),(151,0.)])
    twist=flow(t,[(1,-4.),(27,-7.),(47,2.),(68,6.),(93,9.),(110,1.4),(127,3.5),(151,2.3)])
    hip=root+vr([.012*(1.-launch)+.0096*math.sin(t*.071),.017-.028*flt+.011*bump(t,118,132,145),.968-crouch])
    p.core(hip,rad(lean),yaw=rad(twist),roll=rad(bank),pitch=rad(down),look=look,root=root)
    p.info.update(translation=root.tolist())
    for side,h in SIDE.items():
        flex=(.5+.5*h)
        # Non-synchronous knee recovery, toe-off and heel settling.
        trail=flow(t-2.25*h,[(1,0.),(37,0.),(52,.392),(67,.91),(81,1.),(105,.71),(116,.318),(125,0.),(151,0.)])
        curl=(.18+.82*flex)*trail
        offset=vr([h*(.181+.041*trail),.078+.061*h+.245*trail+.175*curl,.137+.165*trail+.201*curl])
        offset[2]+=.058*bump(t,31 if h<0 else 37,46 if h<0 else 53,69)
        offset[2]+=.023*bump(t,116,124,130) if h>0 else 0.
        if h>0:offset[1]+=.046*bump(t,69,84,113)
        else:offset[1]-=.034*bump(t,66,93,124)
        foot=root+offset
        p.leg(side,foot,RX(rad(25*trail+17*curl+4*bump(t,38,46,59)))@RZ(rad(h*(4.8+6.*trail))),pole=vr([h*(.25+.136*trail),-1.,.13]))
    # Launch palm is hooked on a vertical rail. Open the thumb web before withdrawing laterally.
    G0=RZ(rad(26))@grip_frame('l')
    a=phalanges(thumbroll(barq,.43*bump(t,7,22,33)),release)
    W0=LFT_POST-G0@a[21:24]*.001
    G1=RZ(rad(27))@grip_frame('l',rad(58+17*flt))
    W1=root+vr([.316+.03*flt+.042*bump(t,92,109,129),-.127-.052*flt+.085*bump(t,69,87,109)-.074*bump(t,105,124,146),1.05+.069*flt+.091*bump(t,87,103,129)-.055*bump(t,124,132,146)])
    u=sat((t-40)/26.)
    relax=s(u)
    arc=(4.*u*(1.-u))**2.35
    a[:21]=lerp(a[:21],loose(barq,.27-.16*flt+.065*bump(t,119,130,145),t,'l')[:21],relax)
    W=lerp(W0,W1,relax)
    W[0]-=.043*arc
    W[1]+=.106*arc
    G=amount(G0,G1,relax)
    p.arm('l',W,G,a,pole=[.50,.52,-1.],reaching=.13*launch-.056*flt,raise_arm=.067*(1.-relax),follow=.49*relax)
    # Intercept a transverse handle. It descends only after the catch, independently of head roll.
    bar=vr([-.205,-LFT_RUN-.442,1.372+.265*(1.-dock)])
    openr=1.-catch
    q=phalanges(thumbroll(barq,.4*bump(t,107,120,143)),openr)
    end=down_frame('r',-.438)
    W2=bar-end@q[21:24]*.001
    adjust=ease(t,76,94)
    Wfree=root+vr([-.313+.04*flt-.041*bump(t,18,39,60),-.249-.228*flt+.052*bump(t,12,30,46),1.134+.276*flt-.052*bump(t,5,24,42)+.041*bump(t,55,72,86)])
    W=lerp(Wfree,W2,adjust)
    start=grip_frame('r',rad(26.-51.*flt))
    q[:21]=lerp(loose(barq,.285-.197*flt,t,'r')[:21],q[:21],adjust)
    p.arm('r',W,amount(start,end,ease(t,56,92)),q,pole=[-.60,.05,-1.],reaching=.16+.15*flt,raise_arm=.042+.07*flt)
    p.info.update(hold_left=1.-release,catch_right=catch,bar=bar.tolist(),rails={'Rail_01':raildef(LFT_POST,2,.305),'Intercept':raildef(bar,0,.322)})
    return p.finish()


