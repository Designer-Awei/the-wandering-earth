"""In-place surface locomotion and upper-body clips for the original SH cabin skeleton."""
from pathlib import Path
import sys,math,json
import numpy as np
WORK=Path(__file__).resolve().parents[1];HOME=WORK.parent;V2=HOME/'CharacterLab/Iteration/V2'
# The local Foundry copy uses the existing rig by read-only reference.
if HOME.name=='B5_Foundry':V2=HOME.parent/'CharacterLab/Iteration/V2'
sys.path.insert(0,str(V2/'Rig'))
from motion_a import *
from math import sin,cos,pi
SAMPLES=posespec()
# CMU Graphics Lab, captures 35_01, 35_17, 16_45. See QA/Mocap/SOURCES.md.
CAP={}
for _tag in (() if HOME.name=='B5_Foundry' and not (WORK/'QA/Mocap').is_dir() else ('walk','jog','run')):
    with np.load(WORK/'QA/Mocap'/(_tag+'.npz'),allow_pickle=False)as _f:CAP[_tag]=dict(_f)
with np.load(P/'QA/A_rest.npz') as raw:
    rest=raw['verts']
SOLES={k:rest[(rest[:,2]<.098)&(rest[:,0]*s>0)]-SAMPLES[0]['foot_'+k]for k,s in SIDE.items()}
POD=vr([.014,-.177,.0515])
SUPPORT=RZ(rad(13.2))@RX(rad(96.3))
RAKE=RX(rad(8.5))
CONTACT_THUMB=np.array(json.loads((WORK/'Data/ThumbWithin.json').read_text(encoding='utf8')),dtype=float)
BASIS=vr([[0.,-1.,0.],[-1.,0.,0.],[0.,0.,1.]])
SPEED={'Walk':181.,'Run':424.,'Low':112.}
STRIDE={'Walk':1.47,'Run':2.68,'Low':1.06}
# Real distances per complete cycle, in metres. Cardinal and diagonal clips are authored independently.
SPAN={'Walk':(1.47,1.27,1.24,1.41,1.22),'Run':(2.68,2.19,2.16,2.47,2.14),'Low':(1.06,.923,.96,1.01,.911)}
LOOP={'Walk':36,'Run':36,'Low':40}
DIR={'Front':0.,'Back':180.,'Left':90.,'Right':-90.,'FrontL':45.,'FrontR':-45.,'BackL':135.,'BackR':-135.}
DUR={'Ready':96,'Focus':60,'Travel':36,'Sprint':36,'ShortFocus':60,'ShortBurst':9,'Exchange':51,'Switch':24,'Pulse':9,'AimedPulse':9,'Lift':27,'Land':14,'Fold':30,'AirArms':27,'Compress':14,'TrackUp':30,'TrackDown':30}
DUR.update({kind+side:LOOP[kind] for kind in STRIDE for side in DIR})
SOLO={('Solo'+k):k for k in ['Ready','Travel','Sprint','AirArms','Compress','Exchange','Pulse','TrackUp','TrackDown','Switch']}
DUR.update({k:DUR[n] for k,n in SOLO.items()})
def blend(a,b,r):return a+(b-a)*r
def fkey(x,*pairs):return flow(x,pairs)
def smooth01(r):return r*r*(3.-2.*r)
def staget(phase,basespeed):
    return max(0.,min(1.,phase))
def trunk(p,hip,tilt,sway,twist,hipYaw,hipRoll,nod,gaze):
    p.set('root',I,vr([0.,0.,0.]))
    p.set('pelvis',RZ(hipYaw)@RX(tilt*.22)@RY(hipRoll),hip)
    # Distribute counter-rotation and translation from the hips into the upper thorax.
    for bone,w in [('spine_01',.34),('spine_02',.69),('spine_03',1.)]:
        p.set(bone,RZ(blend(hipYaw,twist,w))@RX(tilt*(.25+.75*w))@RY(blend(hipRoll,sway,w)))
    p.set('neck_01',RZ(.44*twist+.56*gaze)@RX(.46*tilt+.54*nod)@RY(sway*.56))
    p.set('head',RZ(gaze)@RX(nod)@RY(sway*.25))
    p.info['eye']=(p.pos['head']+p.orient['head']@vr([0.,-.107,.059])).tolist()
def ground(p,kind,side,c):
    run=float(kind=='Run');low=float(kind=='Low');q=2*pi*c
    heading=DIR[side];diag=abs(heading) in [45.,135.];back=abs(heading)>90.
    lateral=abs(heading)==90.
    yaw=heading-(180.*np.sign(heading) if back else 0.)
    idx=4 if diag and back else 3 if diag else 2 if lateral else 1 if back else 0
    stride=SPAN[kind][idx]
    tang=RZ(rad(heading))@(-Y)
    turn=rad(yaw*(.70 if lateral else .73))
    across=RZ(turn)@X
    step=1.-2.*back
    # Optical marker traces provide weight transfer, asymmetric arm timing and
    # compression. SH owns the bone lengths. Contacts are rebuilt on the thick boot.
    k=CAP['run' if run else 'walk']
    mainq=(c*step)%1.
    def read0(clip,key,t):
        pos=(t%1.)*120.; j=int(pos)%120
        return blend(clip[key][j],clip[key][(j+1)%120],pos-int(pos))
    def readc(key,t):
        a=read0(k,key,t)
        if not run:return a
        return blend(a,read0(CAP['jog'],key,t),.20+.19*lateral+.18*back)
    hiptravel=readc('pelvis_d',mainq)
    hips=readc('pelvis_rot',mainq)
    ribs=readc('spine_rot',mainq)
    shoulders=readc('shoulder_rot',mainq)
    base=rad(yaw*(.548 if lateral else .63))
    stepq=2*pi*mainq
    contact=.54-.26*run+.062*low
    # A small additional mass off the spine, and restrained load transfer under a crouch.
    amp=1.-.29*low
    pop=.912 if run else 1.12
    transfer=hiptravel[0]*pop+(.004+.004*run+.013*low)*cos(stepq-.55)
    h=.897-.048*run-.316*low+hiptravel[2]*(1.2-.15*run-.44*low)
    hip=vr([.002,.008+.121*low,h])+across*transfer+step*tang*(-.004-hiptravel[1]*.81)
    tilt=(rad(10.25+10.47*run+13.59*low-4.1*back-4.54*lateral)
          +amp*(.69*ribs[1]+.64*shoulders[1]+rad(.68*sin(2*stepq-.92))))
    swing_yaw=(hips[0]*1.30+rad(.54*sin(stepq)))*amp
    twist=rad(-4.41-3.4*run)+base*.237+amp*(shoulders[0]*(1.47-.54*run)+rad(-1.77*sin(stepq-.15)))
    sway=amp*(shoulders[2]*.86+rad(-1.52*cos(stepq-.38)))+rad(tang[0]*(2.58+3.46*run))
    hiproll=hips[2]*amp*(.83+.023*run)
    boot=[]
    for h,sign in SIDE.items():
        ph=(c+(.5 if sign<0 else 0.)+.5*contact)%1.
        x=ph/contact;reach=.5*stride*contact
        d=(ph-.5*contact)
        a=-d*stride
        time=((c-(.5 if sign<0 else 0.))*step)%1.
        # Align the heel passes of each leg. In reverse, the sequence is traversed
        # in reverse order before the diagonal component is applied.
        stamp=(time+(k['event_'+h][1]))%1.
        amp0=(1.-.44*back-.28*lateral-.31*low)
        off=(.080+.042*run)*amp0
        toe=lift=fan=0.
        width=.113-.015*run+.046*low+.029*lateral+.01*diag
        foot_yaw=turn+rad(sign*(4.1+3.3*low)+(.12 if lateral else .079)*yaw)
        if x<=1.:
            u=1.-x if back else x
            bend=(-14.4+13.1*run)*max(0.,1.-u/.177)**2+(33.+9.*run)*ease(u,.809-.016*run,1.)
            toe=rad(bend*amp0)
        else:
            u=(ph-contact)/(1.-contact)
            air=arch(u,0.,1.)
            ramp=smooth01(min(1.,u/.179,(1.-u)/.175))
            a=blend(-reach,reach,smooth01(u))-stride*(1.-contact)*u*(1-u)*(1-2*u)**3
            mark=readc('ankle_'+h,stamp)
            raw_angle=readc('foot_pitch_'+h,stamp)
            depart=rad(33.+9.*run);arrival=rad(-14.4+13.1*run)
            toe=amp0*blend(blend(depart,arrival,u if not back else 1.-u),raw_angle*(.862-.115*run),ramp)
            # Add clearance to the measured trajectory to accommodate a rigid overboot.
            raise0=max(0.,min(readc(k0+'_'+h,stamp)[2]for k0 in ('heel','mt5','toe'))-.0024)
            lift=(raise0*(.96-.235*run)*ramp+air*(.031+.031*run))*(1.-.34*back-.355*lateral-.39*low)
            fan=sign*air*(.016+.023*lateral+.029*run+.008*(1.-cos(stepq+.43)))
            foot_yaw+=rad(air*sign*(4.34+2.14*run))
        r=RZ(foot_yaw)@RX(toe)
        # Rotate around the loaded edge of the sole. On the free arc the ankle, not
        # the contact point, follows the mocap trajectory.
        pt=vr([0.,-.219 if toe>0 else .062,-.127])
        shift=(RZ(foot_yaw)-r)@pt
        local=across*(sign*width+fan)+(a-off*step)*tang+shift
        if x>1.:
            factor=(stride/(2.788 if run else 1.446))
            raw=across*(sign*width+fan)-step*tang*(mark[1]*factor*.99)
            local=blend(local,raw,ramp*(.988-.34*lateral-.26*back-.57*low))
        pos=local+vr([0.,.005+.024*low,.13685])
        pos[2]=.0011+lift-float(np.min(SOLES[h]@r[2]))
        pole=RZ(turn)@vr([sign*(.151+.118*low+.065*lateral)+.038*sin(stepq),-1.,.045])
        boot.append((h,pos,r,pole,ph,x))
    hiprot=RZ(base+swing_yaw)@RX(tilt*.22)@RY(hiproll)
    for h,pos,r,pole,ph,x in boot:
        pivot=hiprot@(SAMPLES[0]['thigh_'+h]-SAMPLES[0]['pelvis'])
        dy=pos-hip-pivot
        ceiling=pos[2]-pivot[2]+math.sqrt(max(.013,.8215**2-np.dot(dy[:2],dy[:2])))
        if hip[2]>ceiling-.005:
            hip[2]=min(ceiling,hip[2])
    trunk(p,hip,tilt,sway,twist,base+swing_yaw,hiproll,
        rad(3.83+3.26*run+1.1*low+.84*sin(2*stepq-1.11)),rad(-1.3*sin(stepq-.68)+tang[0]*1.62))
    for h,pos,r,pole,ph,x in boot:
        p.leg(h,pos,r,pole)
        p.info['sole_'+h]=dict(phase=ph,weight=float(x<=1.),anchor=pos.tolist())
    p.info['stride_cm']=stride*100.
    p.info['move_dir']=tang.tolist()
    return q
PIVOT=('SwivelRight','SwivelLeft')
DUR.update({k:36 for k in PIVOT})
def turning(p,kind,c):
    # A stationary turn has two alternating planted boots. The planted foot counters
    # the ground yaw, the free foot clears the floor and steps to the new heading.
    q=2*pi*c;direction=1. if kind=='SwivelRight' else -1.
    pitch=rad(10.1+.89*sin(2*q-.62));weight=cos(q-.34)
    hip=vr([.032*weight,.032+.007*sin(q-.26),.906-.012*cos(2*q+.37)])
    trunk(p,hip,pitch,rad(-2.57*weight),rad(-3.21-4.23*direction+2.51*sin(q-.58)),
        rad(2.17*direction+3.02*sin(q-.3)),rad(-3.61*cos(q+.14)),
        rad(3.12+.66*sin(2*q)),rad(-6.18*direction))
    for h,sign in SIDE.items():
        duration=.564
        z=(c+(.5 if sign<0 else 0.)+.5*duration)%1.
        bend=0.;spring=0.;spread=0.
        u=z-.5*duration
        if z>duration:
            v=(z-duration)/(1.-duration)
            u=blend(.5*duration,-.5*duration,smooth01(v))+(1.-duration)*v*(1-v)*(1-2*v)**3
            bend=rad(11.94*arch(v,.0,.94)-4.*arch(v,.63,1.))
            spring=.071*arch(v,0.,1.);spread=.018*sign*arch(v,0.,1.)
        across=rad(direction*62.*u)
        shoe=RZ(across+rad(sign*5.1))@RX(bend)
        pos=RZ(across)@vr([.165*sign+spread,.033-sign*.047,0.])
        pos[2]=spring+.00135-float(np.min(SOLES[h]@shoe[2]))
        p.leg(h,pos,shoe,[.24*sign+direction*.03,-1.,.038])
    return q
WEIGHTLESS=['Suspend','Coast','Push','Check','ArcLeft','ArcRight','Ascend','Descend']
DUR.update({k:84 for k in WEIGHTLESS})
def unloaded(p,kind,c):
    # Body-space articulation for the outside of the station. The capsule integrates
    # inertia independently. Only the drifting limbs and spine inherit the slow cycle.
    q=c*2*pi;side=float(kind=='ArcLeft')-float(kind=='ArcRight')
    coast=float(kind=='Coast');push=float(kind=='Push');stop=float(kind=='Check')
    climb=float(kind=='Ascend');sink=float(kind=='Descend');r=abs(side)
    phase=q+.419*sin(q-.611)
    w=sin(phase);s=cos(phase-.62);z=.61*sin(phase-.81)+.36*cos(2*phase+.9)
    hip=vr([-.017*side-.006*w,.019+.061*push-.091*stop+.013*z,.913+.014*s+.03*climb-.017*sink+.018*stop])
    tilt=rad(10.4+10.3*coast+28.3*push+5.7*r-17.8*stop+8.6*sink-4.7*climb+2.9*z-.718*cos(2*q))
    yaw=rad(-5.1-5.8*push+3.6*stop-11.3*side+3.9*s)
    lean=rad(-2.61+9.81*side+3.19*w)
    trunk(p,hip,tilt,lean,yaw,rad(4.2+6.72*push+13.04*side+5.63*w),rad(-3.2+5.8*side+2.31*s),
        rad(4.1+6.5*push-6.3*climb+12.1*sink+.96*cos(phase+.1)),rad(-.81-5.*side+2.23*sin(phase-.5)))
    # Legs trail the pack on boost. When arrested, draw the leading knee in first,
    # then let the other boot pass forward before returning to neutral.
    for h,sign in SIDE.items():
        a=phase+sign*.752
        lag=sin(a-.37);bend=cos(a-.88);free=sign*side
        x=sign*(.168+.019*coast+.046*stop+.041*r+.036*sink+.022*lag)-.136*side+.017*w
        y=(.106-.164*sign+.042*lag+.114*coast+(.357+.108*sign)*push
           -(.338-.015*sign)*stop +(.087-.122*free)*r+.049*climb+.021*sink+.064*w*sign)
        h0=(.292+.029*sign+.049*bend+.022*w*sign+.046*coast
            +(.141-.035*sign)*push+(.174+.047*sign)*stop+(.153+.014*free)*r+.029*climb+.212*sink)
        pitch=(12.87-13.4*sign+7.1*lag+14.5*coast+34.6*push
            -21.4*stop+13.*r+8.2*climb+9.55*sink)
        yaw0=sign*(8.8+3.7*bend+3.1*stop)+8.2*side+4.51*w
        pole=vr([sign*(.284+.199*sink+.14*stop)+.134*side+.115*lag,-1.,.081])
        p.leg(h,vr([x,y,h0]),RZ(rad(yaw0))@RX(rad(pitch))@RY(rad(sign*3.4+3.4*w)),pole)
    p.info['inertial']=(push,stop,coast,side,climb,sink)
    return q
def torso(p,kind,c):
    q=c*2*pi
    low=float(kind=='Fold');flight=float(kind=='Lift')
    air=sin(pi*c) if flight else 0.
    settle=0. if kind!='Land' else fkey(c,(0.,0.),(.25,1.),(.50,.37),(.78,-.06),(1.,0.))
    vent=.0032*sin(q)
    hip=vr([.005+.017*low+.003*cos(q),.015+.148*low+.065*settle,.920-.343*low+.012*air-.122*settle+vent])
    p.core(hip,rad(7.+16.5*low+8.9*settle-2.9*air),yaw=rad(1.3*low-3.35*air),roll=rad(.83+1.09*air),pitch=rad(2.8+low+2.*settle),look=rad(.6))
    for h,sign in SIDE.items():
        pt=vr([sign*(.17+.025*low),.04-.052*sign,.1368])
        if flight:
            pt+=vr([sign*.026*air,(.087-.182*sign)*air,(.187-.024*sign)*air])
        r=RZ(rad(sign*6.))@RX(rad(air*(20.-13.*sign)))
        p.leg(h,pt,r,[sign*(.19+.085*low),-1.,.045])
    return q
def brace(p,kind,q,c,passage=None,closed=None):
    # Free sleeve. Weight shifts slightly forward on landing, then lags as the shoulders return.
    t=.5-.5*cos(q)
    p0=vr([.251,-.201,1.033])
    p0+=vr([.006*cos(q+.81),-.005*sin(q),.008*sin(q-.81)])
    turn=-13.;tilt=12.;banks=-21.;curl=.42;lead=.125;lift=.063
    if kind in ('Travel','Sprint'):
        pace=float(kind=='Sprint')
        pend=sin(q-.64)
        p0+=vr([.018+.018*pace-.042*pend,-.062-.029*pace-(.051+.020*pace)*pend,
                .050+.068*pace+(.071+.075*pace)*pend+.017*cos(2*q-.59)])
        turn-=15.+12.*pend;tilt+=7.-10.*pend;banks-=6.*pend;curl+=.071*pace
    if kind in ('ShortFocus','ShortBurst'):
        f=sin(q*.5)**2 if kind=='ShortBurst' else .0
        p0=vr([.211,-.381,1.288]) + vr([.003*cos(q),.028*f,.009*f+.0013*sin(q)])
        turn=-34.;banks=-43.;tilt=-13.;lead=.258;lift=.071;curl=.54
    if kind=='AirArms':
        p0+=vr([.087,.006,.079])*sin(pi*c);turn+=11.*sin(q)
    if kind=='Compress':p0+=vr([-.033,-.089,.014])*sin(pi*c)
    if kind=='Pulse':p0+=vr([-.007,-.002,.019])*t
    # The small outfit retains the portable induction cell in the off hand.
    # Match the final low carry at both ends, including the wrist roll.
    if kind in ('TrackUp','TrackDown'):
        s=1. if kind=='TrackUp' else -1.
        p0+=vr([.021,-.05,.017+.043*s]);tilt-=14.*s
    f=RZ(rad(turn))@RX(rad(tilt))@RY(rad(banks))@grip_frame('l')
    fingers=loose(barq,curl,27.+sin(q)*7.,'l');pole=vr([.62,.11,-1.]);follow=.72
    if closed is not None:fingers=closed.copy()
    if passage is not None:
        v,W,Q,relax,pop=passage
        p0=blend(p0,W,v)
        f=amount(I,Q@f.T,v)@f
        fingers=blend(fingers,relax,v);pole=blend(pole,vr([pop,.17,-1.]),v)
        follow*=1.-v;lead=blend(lead,.468,v);lift=blend(lift,.062,v)
    p.arm('l',p0,f,fingers,pole=pole,reaching=lead,raise_arm=lift,follow=follow)
    palm=p.orient['hand_l']@mirror('l')@p.basis
    # Rigid socket on the real hand. Both views and both equipment states share it.
    return p.pos['hand_l']+palm@barq[21:24]*.001,palm@(RZ(rad(-95.))@grip_frame('l')).T
def sample(kind,frame):
    p=Pose(*SAMPLES)
    c=float(frame)/DUR[kind]
    solo=kind in SOLO or kind.startswith('Short')
    kind=SOLO.get(kind,kind)
    gait=next((n for n in STRIDE if kind.startswith(n)),None)
    if gait:q=ground(p,gait,kind[len(gait):],c)
    elif kind in PIVOT:q=turning(p,kind,c)
    elif kind in WEIGHTLESS:q=unloaded(p,kind,c)
    else:q=torso(p,kind,c)
    # Gamespace emitter. Both gloves use the fitted SH handle constraints.
    a=sin(q);b=1.-cos(q);v=a*b*.68
    tip=vr([-.111,-.356,1.344]);pitch=1.32;yaw=8.34;bank=1.54
    crossfade=fkey(c,(0.,0.),(.116,0.),(.397,1.),(.607,1.),(.902,0.),(1.,0.)) if kind=='Switch'else .0
    if solo:
        tip+=vr([.032,-.072,.006])*(1.-crossfade);pitch-=1.42*(1.-crossfade);yaw-=3.63*(1.-crossfade);bank-=2.13*(1.-crossfade)
    pinch=.11+.052*a
    delta=vr([0.,0.,0.]);secondary=I.copy()
    eye=vr([0.,-.030,1.624])
    aimed=kind in ('Focus','AimedPulse','ShortFocus','ShortBurst')
    if aimed:
        tip=vr([0.,-.388 if kind.startswith('Short') else -.368,1.446 if kind.startswith('Short') else 1.3477]);pitch=0.;yaw=0.;bank=0.
    if kind in ('Ready','Focus','ShortFocus'):
        tip+=vr([.003*v,-.002*v,.0046*v])*(.16 if aimed else 1.)
        pitch+=.41*a*(.14 if aimed else 1.);yaw+=.32*v*(.17 if aimed else 1.);bank+=.4*v*(.23 if aimed else 1.)
    if kind in PIVOT:
        lean=1. if kind=='SwivelRight'else -1.
        tip+=vr([-.025*lean+.009*cos(q),-.007*cos(2*q),-.014+.009*sin(2*q-.46)])
        pitch+=2.34*sin(q)+2.61
        yaw-=3.14*lean+1.83*cos(q)
        bank-=4.88*lean
    if kind in WEIGHTLESS:
        push,stop,coast,sway0,climb,sink=p.info['inertial']
        tip+=vr([.014*sin(q-.53)+.023*push-.028*sway0,-.009*cos(q)-.029*push+.004*stop,
            -.036+.028*sin(q+.081)-.047*push-.009*coast+.025*stop+.022*climb-.025*sink])
        pitch+=3.85+1.82*cos(q-.535)+5.3*push-4.8*climb+5.2*sink
        yaw+=5.15+6.8*push+4.28*sin(q+.692)-5.8*sway0
        bank+=-5.16-6.8*push+3.76*cos(q-.18)-2.12*stop+6.8*sway0
    if kind=='Travel':
        tip+=vr([.009*cos(q+.43),.004*sin(q*2.),-.012+.009*cos(2*q-.39)])
        pitch+=.95*sin(2*q-.83);bank-=1.89*sin(q-.52);yaw+=1.22*cos(q-.41)
    if kind=='Sprint':
        tip+=vr([.041+.016*cos(q+.59),.020+.013*sin(q*2.-.5),-.047-.018*cos(2*q-.72)])
        pitch+=10.96+3.43*sin(q*2-.7);bank-=7.69+5.2*sin(q-.61);yaw+=19.3+4.78*cos(q-.33)
    if gait:
        run=float(gait=='Run');low=float(gait=='Low')
        move=p.info['move_dir'];cross=move[0]
        # The chest leads the swing. The carried mass lags laterally, then settles after heel contact.
        ratio=(1.-.28*low)
        lag=sin(q-.68)*(-1 if move[1]>.3 else 1.)
        tip+=vr([.013+run*.033-(.023+.035*run)*lag+.008*cross,.010+.013*run+(.007+.014*run)*sin(2*q-1.22),
                 -.025-.048*run+.017*low-(.013+.016*run)*cos(2*q-.86)+(.009+.018*run)*lag])*ratio
        pitch+=4.26+11.24*run+(1.25+3.8*run)*sin(2*q-.94)+1.86*lag
        yaw+=5.21+17.9*run-2.*low-(3.99+3.87*run)*lag
        bank-=3.2+9.7*run+(3.21+3.93*run)*cos(q-.74)
    if kind=='AirArms':
        tip+=vr([.015*sin(2*pi*c),.018*sin(pi*c),fkey(c,(0.,-.025),(.16,-.041),(.48,.009),(.84,.051),(1.,.016))])
        pitch+=fkey(c,(0.,2.),(.18,5.2),(.56,-2.4),(.85,-4.),(1.,-1.8))
        bank-=4.*sin(pi*c)
    if kind=='Compress':
        j=fkey(c,(0.,0.),(.26,1.),(.53,.33),(.74,-.085),(1.,0.))
        tip+=vr([-.011,.014,-.060])*j;pitch+=6.32*j;bank-=3.2*j
    if kind=='Switch':
        drop=fkey(c,(0.,0.),(.14,-.04),(.43,.966),(.5,1.),(.63,.757),(.86,-.034),(1.,0.))
        turn=sin(2*pi*c)**3
        tip+=vr([.004*turn,.100*drop+.012*turn*turn,-.180*drop]);pitch+=16.1*drop;bank+=9.25*turn;yaw-=8.3*turn
        delta=vr([.196,.033,-.066])*crossfade
        secondary=RZ(rad(16.*crossfade))@RX(rad(24.*crossfade))
    if kind=='Exchange' and solo:
        import ion_pass
        tip,pitch,yaw,bank,pinch=ion_pass.present(c,tip,pitch,yaw,bank,pinch)
    if kind=='Exchange' and not solo:
        present=fkey(c,(0.,0.),(.13,.74),(.23,1.),(.42,.82),(.70,.956),(.76,1.),(.90,.14),(1.,0.))
        out=fkey(c,(0.,0.),(.15,0.),(.23,.244),(.37,.85),(.47,1.),(.55,.906),(.69,.164),(.761,0.),(1.,0.))
        buckle=bump(c,.665,.762,.81)-.72*bump(c,.764,.836,.94)
        sweep=arch(c,.13,.47)+.62*arch(c,.47,.76)
        tip+=vr([.032*present,.016*present+.014*out,.038*present+.017*buckle])
        pitch-=4.5*present+2.46*buckle;yaw-=8.24*present-2.*sweep;bank-=12.*present-4.5*buckle
        delta=vr([.159*out+.047*sweep,.103*out,-.342*out-.011*sweep])
        secondary=RX(rad(49.*out+5.*sweep))@RY(rad(-19.*out))@RZ(rad(12.*sweep))
        pinch+=.42*bump(c,.65,.76,.84)+.19*present
    if kind in ('Pulse','AimedPulse','ShortBurst'):
        j=fkey(c,(0.,0.),(.118,1.),(.28,.743),(.63,-.116),(.81,.03),(1.,0.))*(.64 if aimed else 1.)
        tip+=vr([.0039,.039,.015])*j;pitch-=4.9*j;bank-=2.1*j;yaw+=.96*j;pinch+=.49*j
    if kind in ('TrackUp','TrackDown'):
        tilt=rad(-30. if kind=='TrackUp' else 24.5)
        pivot=vr([0.,.008,1.41]);tip=pivot+RX(tilt)@(tip-pivot);pitch+=math.degrees(tilt)
        if kind=='TrackDown':tip+=vr([.036,.011,.044])
    if gait or kind in WEIGHTLESS or kind in PIVOT or kind in ('Fold','Lift','Land'):
        tip+=p.pos['spine_03']-vr([0.,.013,1.355])
    # Keep the padded chest clear. Inertial support comes from the protracted clavicle on the left.
    if not solo or kind=='Switch':
        correction=.018
        if gait:
            correction=(.030+.012*run+.008*low)+(.008+.008*run)*sin(2*q-1.22)
            if kind=='WalkLeft':correction+=-.009+.014*cos(q-.098)
            if kind=='WalkBackR':correction-=.003
        if kind in PIVOT:correction=.023
        if kind in WEIGHTLESS:correction=.029+.003*cos(q-.522)-(.014-.013*max(0.,-cos(q-.52))**2)*stop+.006*abs(sway0)
        if kind=='Travel':correction=.015+.004*sin(q*2.)
        if kind=='Sprint':correction=.033+.011*sin(q*2.-.5)
        if kind=='AirArms':correction=.014+.017*sin(pi*c)
        if kind=='Compress':correction=.011
        if kind=='TrackDown':correction=.062
        if kind=='TrackUp':correction=.016
        if kind=='Exchange':correction+=.014*present+.011*out
        if kind=='Switch':correction+=.063*drop+.014*turn*turn
        if kind=='Pulse':correction+=.037*j
        if kind=='AimedPulse':correction=.012+.019*j
        tip[1]-=correction*(crossfade if solo else 1.)
    D=RZ(rad(yaw))@RY(rad(bank))@RX(rad(pitch))
    origin={'l':tip+D@POD+delta,'r':tip}
    axis={'r':D,'l':secondary@D@SUPPORT}
    for h,sign in SIDE.items():
        q0=barq.copy()
        pressure=min(1.,max(0.,pinch*1.29+(.071 if h=='r' else 0.)))
        q0[16:21]=blend(CONTACT_THUMB[0],CONTACT_THUMB[1],pressure)
        G=axis[h]@(RAKE if h=='r'else I)@RZ(rad(27. if h=='r' else -95.))@grip_frame(h)
        elbow=sign*(.56+.13*(h=='r')+.13*(kind=='Sprint')+.17*(gait=='Run'))+((.131+.117*run)*sin(q-.53) if gait else .0)
        if gait and h=='r':elbow-=.317*run*(.5+.5*sin(q-.131))**2
        if kind=='Switch': elbow+=.28*sign*drop
        if kind=='Exchange' and not solo and h=='l':elbow+=.22*present
        if h=='l' and solo:
            passage=(crossfade,origin[h]-G@q0[21:24]*.001,G,q0,elbow)if kind=='Switch' else None
            if kind=='Exchange':passage=ion_pass.receive(c,tip,D,q0)
            origin[h],axis[h]=brace(p,kind,q,c,passage,q0);continue
        p.hold(h,origin[h],G,q0,pole=[elbow,.17,-1.],reaching=.194+.274*(h=='l'),raise_arm=.062+.038*aimed)
    p.info.update(tool=origin['r'].tolist(),tool_axis=axis['r'].tolist(),pod=origin['l'].tolist(),pod_axis=axis['l'].tolist(),view_eye=eye.tolist())
    return p.finish()
def seq(label):
    return [sample(label,j)for j in range(DUR[label]+1)]
def test():
    for k,d in DUR.items():
        row=seq(k);peak={n:round(max(abs(v.err[n])for v in row)*1000.,2)for n in row[0].err}
        bend=[round(max(v.info['wrist_bend_'+s]for v in row))for s in ('r','l')]
        if max(peak.values())>.01 or max(bend)>62 or k=='Ready':print(k,peak,bend)
if __name__=='__main__':test()
