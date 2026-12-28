"""Character animation for two fictional hand-held survey instruments.
All poses operate in metres on the same cabin glove skeleton. The right hand leads a shared
tool transform. The left hand holds a separate illuminated power pod. No game logic is included.
"""
from motion_a import *
from math import sin,cos,pi
LENGTH={'Idle':121,'Reload':73,'Swap':43,'Jump':55,'Crouch':73}
FPS_ORDER=['Idle','Reload','Swap','Jump','Crouch']
EVENTS={'Idle':[(1,'Inhale'),(61,'Exhale'),(121,'Loop')],
 'Reload':[(1,'Ready'),(9,'Present'),(15,'Cell_free'),(30,'Change'),(46,'Align'),(51,'Seat'),(57,'Settle'),(73,'Ready')],
 'Swap':[(1,'Ready'),(6,'Lower'),(21,'Tool_B'),(33,'Catch'),(43,'Ready')],
 'Jump':[(1,'Ready'),(9,'Load'),(15,'Lift'),(23,'Apex'),(31,'Land'),(36,'Compress'),(47,'Recover'),(55,'Ready')],
 'Crouch':[(1,'Ready'),(5,'Drop'),(21,'Low'),(41,'Rise'),(62,'Settle'),(73,'Ready')]}
POD=vr([.222,-.047,-.011])
STEM=.232
RADIUS=.020
def spline01(v):return s(v)
def cubic_key(t,a,b,xb,xe,dx1=0.,dx2=0.):
    if t<a:return xb
    if t>=b:return xe
    d=b-a;u=(t-a)/d
    return xb+(xe-xb)*s(u)+u*(1.-u)*d*((1.-u)*dx1-u*dx2)
def bounce(t):
    # 16 intervals airborne. The pelvis enters and leaves the free-flight arc tangentially.
    h=.5*9.81/900.;v=16.*h
    if t<9:return cubic_key(t,1,9,0.,-.154)
    if t<15:return cubic_key(t,9,15,-.154,.038,0.,v)
    if t<31:return .038+h*(t-15)*(31-t)
    if t<36:return cubic_key(t,31,36,.038,-.169,-v,0.)
    return flow(t,[(36,-.169),(41,-.073),(47,.004),(51,-.003),(55,0.)])
def airborne(t):return max(0.,.5*9.81*(t-15)*(31-t)/900.)
def named_input(t,keys):return flow(t,keys)
def game_pose(z,p,t):
    t=max(1.,min(float(LENGTH[z]),float(t)))
    n=LENGTH[z]-1
    c=(t-1)/n
    q=math.tau*c
    a=sin(q)*(1.-cos(q))*.68
    breath=a if z=='Idle' else .64*a
    shift=.0045*a;back=.0018*breath;drop=.0037*breath
    lean=.81*breath;yaw=-1.1*breath;roll=.42*breath;pitch=.56*breath;look=.63*breath
    root=vr([0.,0.,0.]);lag=.0017*breath
    tool=vr([-.003*a,-.004*breath,lag])
    dPitch=-.94*a;dYaw=.8*a;dRoll=-.37*breath
    pod=vr([0.,0.,0.]);S=I.copy()
    rload=lload=.16*(1-cos(q))
    version=0;cell=0;loading=0.;swap=0.;push=0.
    if z=='Reload':
        show=flow(t,[(1,0.),(8,.81),(15,1.),(27,.825),(43,.968),(51,1.),(60,.39),(67,0.),(73,0.)])
        out=flow(t,[(1,0.),(13,0.),(18,.236),(26,.861),(30,1.),(34,.958),(41,.471),(47,.112),(51,0.),(73,0.)])
        sweep=arch(t,13,31)+.87*arch(t,31,51)
        tr=bump(t,46,51,55);settle=bump(t,52,57,65)
        shift+=.013*show-.016*out
        back-=.012*show
        lean+=1.27*show+.69*out;roll+=1.51*show-1.85*out
        yaw+=4.4*show-3.21*out
        look+=4.6*show+3.9*out;pitch+=3.87*show+1.38*out
        tool+=vr([.011*show-.031*out,.021*show+.025*out,.041*show+.008*out+.011*tr-.016*settle])
        dPitch+=-3.45*show+1.84*out+2.1*settle
        dYaw+=-7.2*show+3.3*out
        dRoll+=-5.3*show+2.17*out+1.36*tr
        pod=vr([.104*out+.038*sweep,.149*out+.042*sweep,-.409*out])
        S=RX(rad(42.*out+8.*sweep))@RY(rad(-12.2*out))@RZ(rad(6.93*sweep))
        lload+=.37*bump(t,7,13,25)+.361*bump(t,36,48,58)
        rload+=.23*show
        cell=int(t>=31)
        loading=out
    elif z=='Swap':
        fall=flow(t,[(1,0.),(5,-.036),(10,.214),(17,.893),(21,1.),(25,.842),(31,.189),(35,-.044),(39,.012),(43,0.)])
        turn=bump(t,3,16,25)-.76*bump(t,21,28,38)
        swap=fall;version=int(t>=21)
        shift-=.017*turn;back+=.014*fall;drop-=.029*fall
        lean+=2.84*fall;roll-=1.7*turn;pitch+=1.14*fall;look-=2.5*turn;yaw-=5.83*turn
        tool+=vr([-.037*turn,.152*fall,-.383*fall+.019*turn])
        dPitch+=47.*fall;dRoll+=10.83*turn;dYaw-=10.*turn
        rload+=.18*turn;lload-=.13*turn
    elif z=='Crouch':
        low=flow(t,[(1,0.),(4,-.014),(10,.273),(17,.894),(22,1.),(30,.959),(41,.955),(45,.978),(53,.306),(60,-.028),(65,.014),(73,0.)])
        settle=bump(t,12,21,31)+.64*bump(t,42,48,57)
        push=low
        shift+=.031*low-.011*settle
        back+=.163*low;drop-=.342*low
        lean+=19.1*low+2.6*settle
        yaw+=2.9*low-2.2*settle;roll-=1.65*low
        pitch+=2.4*low+.8*settle;look+=1.9*low
        l=flow(t,[(1,0.),(12,.035),(22,-.037),(34,0.),(46,.019),(53,-.029),(60,.013),(73,0.)])
        tool+=vr([.021*low,-.042*low,.012*low+l])
        dPitch+=-5.7*low-94.*l;dRoll-=3.2*low
        lload+=.31*settle
    elif z=='Jump':
        root[2]=airborne(t)
        drop+=bounce(t)
        crouch=bump(t,1,9,15)
        recover=bump(t,30,36,48)
        off=arch(t,15,31)
        push=.57*crouch+.65*recover
        back+=.065*crouch+.064*recover-.018*off
        shift+=.012*arch(t,10,37)-.015*recover
        lean+=9.8*crouch-1.91*off+12.*recover
        yaw+=-3.32*off+2.48*recover;roll+=1.57*crouch-3.01*off+2.8*recover
        pitch+=3.24*crouch-2.*off+3.14*recover
        look-=2.32*off
        lag=flow(t,[(1,0.),(7,.021),(12,-.01),(16,-.061),(22,-.003),(28,.059),(34,.013),(37,-.046),(43,.009),(48,-.006),(55,0.)])
        tool+=vr([-.022*off+.009*recover,.036*off+.012*recover,lag])
        dPitch+=6.7*off-86.*lag;dRoll+=4.55*off-2.6*recover;dYaw-=4.5*off
        rload+=.25*crouch+.21*recover;lload+=.25*off
    # A balanced, slightly staggered stance. The vertical root remains a separate trajectory.
    p.core(vr([.011+shift,.025+back,.928+drop]),rad(6.4+lean),yaw=rad(-1.24+yaw),roll=rad(.46+roll),pitch=rad(4.1+pitch),look=rad(-.91+look),root=root)
    for h,sign in SIDE.items():
        foot=vr([sign*.190,.054-.058*sign,.1368])
        angle=0.;turn=rad(sign*6.)
        if z=='Jump':
            u=arch(t,15,31)
            foot+=root+vr([sign*.023*u,(.105-.085*sign)*u,(.128+.031*sign)*u])
            angle=rad(flow(t,[(1,0.),(12,0.),(14,6.5),(15,17.5),(17,23.-2.*sign),(22,16.-6.*sign),(25,11.2),(29,23.),(31,17.7),(32,7.5),(35,0.),(55,0.)]))
            # Toe rocker calibrated to minima of both original skinned soles.
            plate=np.interp(math.degrees(angle),[0,.5,1.,1.5,2,3,5,7,10,15,17,20,23,26],[.745,1.846,2.706,3.315,3.873,4.59,5.26,4.89,3.76,1.97,1.29,.31,-.62,-1.5])
            foot[2]+=(.745-plate)*.001
        plant(p,h,foot,angle,turn,[sign*(.19+.09*push),-1.,.045])
    upper=p.pos['spine_03']
    # A world-space carrier frame, animated independently from the camera. The two palms
    # stay attached to its measured cylindrical grips unless the cell is explicitly free.
    R=RZ(rad(1.7+dYaw))@RY(rad(1.6+dRoll))@RX(rad(-15.9+dPitch))
    C=upper+vr([-.163,-.553,.044])+tool
    left=C+R@POD+pod
    rotations={'l':S@R,'r':R}
    anchor={'l':left,'r':C}
    for h,sign in SIDE.items():
        place=anchor[h]
        G=rotations[h]@grip_frame(h)
        q0=thumbroll(barq,lload if h=='l' else rload)
        pole=[sign*(.53+.12*push+.065*swap),.18-.105*swap,-1.]
        p.hold(h,place,G,q0,pole=pole,reaching=.197+.056*push+.073*(h=='l'),raise_arm=.061+.046*push-.127*swap)
    eye=vr(p.info['eye'])
    gaze=RZ(rad(-.31+.42*look))@RX(rad(14.5+.54*pitch))@(-Y)
    up=RY(rad(.28*roll))@Z
    p.info.update(root=root.tolist(),target=(eye+gaze).tolist(),up=up.tolist(),lens_mm=18.2,tool=version,cell=cell,
        axis_r=R.tolist(),axis_l=rotations['l'].tolist(),anchor_r=C.tolist(),anchor_l=left.tolist(),
        free_cell=float(loading),swap=float(swap),stance=float(push))
    return p.finish()

