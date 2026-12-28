"""Re-pose the existing SH cabin gloves for team truck sockets and lift armrests.
Metric right-handed author space. UE X faces the window, UE positive roll is clockwise.
"""
from motion import *
import motion_a as orig
DRV_CENTER=vr([0.,-.5312,.83])
DRV_BIAS=.56
DRV_ANG=32.
DRIVE_REF=np.array([937.5,-104.,427.])
DRIVE_ORIGIN=DRIVE_REF-BASIS@DRV_CENTER*100.
DRV_R=.236;DRV_W=.023
GLOVE=np.asarray(json.loads((WORK/'Data/DriverCollar.json').read_text())['params'])
def truck(angle):
    p=Pose(*SAMPLES);u=angle/DRV_ANG
    turn=RX(DRV_BIAS)@RY(rad(angle))
    p.core(vr([-.006*u,-.028*u*u,.524]),rad(7.416+u*u*3.629),yaw=rad(-4.41*u),roll=rad(-3.198*u),pitch=rad(4.31),look=rad(-10.2*u))
    for n,h in SIDE.items():
        stance=turn@RY(rad(h*24.622))
        grip=DRV_CENTER+stance@vr([h*DRV_R,0.,.0])
        p.hold(n,grip,stance@grip_frame(n),GLOVE,pole=[h*.573,.24-.088*h*u,-1.],reaching=.214-.133*h*u,raise_arm=.067+.099*h*u)
        p.leg(n,np.array([h*.173,-.562+.018*h,.147]),RX(rad(-9.-3.*h))@RZ(h*.07),pole=vr([h*.20,-1.,1.]))
    p.info['held']=[(BASIS@vr(p.info['grip_'+n])).tolist()for n in SIDE]
    return p.finish()
LIFT_ORIGIN=vr([-107.,-134.,10.])
ARMPOSTS={}
for n,h in SIDE.items():ARMPOSTS[n]=vr([.294*h,-.416,.966])
def seated(f):
    p=Pose(*SAMPLES)
    t=f/30.
    k=ease(t,0.,.752)
    hld=ease(t,.428,.949)
    tilt=1.-k
    weight=np.sin(t*3.1415926/.95)*float(t<.95)
    p.core(vr([.0,-.012*tilt,.559+.122*tilt]),rad(3.6+8.21*weight),pitch=rad(4.91+7.4*weight),yaw=rad(-2.49*tilt))
    for n,h in SIDE.items():
        hand=ease(t,.288+.093*h,.821+.093*h)
        flex=phalanges(barq,1.-hand)
        target=ARMPOSTS[n]
        G=grip_frame(n,rad(-4.12*(1.-hand)))
        grip=target+vr([-.066*h*(1.-hand),.144*(1.-hand),.126*(1.-hand)])
        p.hold(n,grip,G,flex,pole=[h*.69,.143,-1.],reaching=.131,raise_arm=.032+.026*hld)
        p.leg(n,vr([h*.181,-.527+.018*h,.146]),RX(rad(-9.-3.*h))@RZ(h*.092),pole=vr([h*.20,-1.,1.]))
    return p.finish()
def pull(frame):
    p=Pose(*SAMPLES);orig.cor(p,frame);return p
def phases():
    yield 'Yoke',[truck(j*.5)for j in range(-64,65)]
    yield 'Seat',[seated(j)for j in range(37)]
    yield 'Ignite',[pull(j)for j in range(1,148)]
def probe():
    for k,poses in phases():
        print(k,'max reach (mm)',round(1000.*max(abs(v)for p in poses for v in p.err.values()),4))
        for p in [poses[0],poses[len(poses)//2],poses[-1]]:
            print('   ',np.round(BASIS@vr(p.info['eye'])*100.,2),' '.join([str(j)+' '+str(round(v*1000,3))for j,v in p.err.items()if abs(v)>.00001]),[round(p.info['wrist_bend_'+k],2)for k in SIDE])
if __name__=='__main__':probe()
