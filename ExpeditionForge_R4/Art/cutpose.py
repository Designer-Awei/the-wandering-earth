"""Interdictor acting beats. Kinematic targets in suit metres, Y back, Z up.
A cue takes a breath, shifts the leading foot load, then settles the two arms.
"""
from motion import *
BOTTOM=np.load(WORK/'Data/Geo/SM_PS_Ion.npz')['v']@np.array([[0.,-1.,0.],[1.,0.,0.],[0.,0.,1.]])
LEN={'D17Watch':114,'D17Signal':30,'D17Release':24,'D17CheckL':20,'D17CheckR':20,'D17Overload':27,'D17Fall':50,'D17Float':34,'D17PaceL':33,'D17PaceR':33}
def path(t,*keys):
    vals=np.asarray([z[1:]for z in keys],dtype='f8')
    out=[flow(t,[(k[0],a)for a,k in zip(values,keys)]) for values in vals.T]
    return np.array(out)
def frame_at(name,index,settle=0,pole2=(.81,1.,-.31)):
    f=index/LEN[name]
    a=2.*pi*f
    watch=name=='D17Watch';cued=name in ('D17Signal','D17Release');react=name in ('D17CheckL','D17CheckR','D17Overload')
    heavy=name=='D17Overload';reverse=name=='D17CheckL'
    d=(-1. if reverse else 1.);air=name=='D17Float';fall=name=='D17Fall'
    p=Pose(*SAMPLES)
    # shoulder preload, focus, arm extension, residual pulse
    q=v=reach=light=e=0.
    if name=='D17Signal':
        q=bump(f,0.,.25,.64)
        v=ease(f,.08,.67)
        reach=ease(f,.23,.87)
        light=ease(f,.04,.54)
        e=bump(f,.44,.74,1.)
    if name=='D17Release':
        q=.14*bump(f,.17,.49,.82)
        v=1.-ease(f,.19,.89)
        reach=1.-ease(f,.23,.95)
        light=1.-ease(f,.085,.77)
        e=-.83*bump(f,.0,.106,.34)
    sc=sin(a)*watch;sw=(.5-.5*cos(a))*watch
    glance=((bump(f,.03,.217,.442)*16.-bump(f,.386,.65,.96)*11.) if watch else 0.)
    hip=vr([.008+.026*sw-.009*q+.012*v,.015+.014*sw+.026*q-.052*v,.92-.026*sw+.004*sc-.044*q-.042*v])
    tilt=6.7-.84*sc+5.3*v+4.27*q
    yaw=-3.+.24*glance+6.*q+7.7*v
    sway=.96-2.3*sw-3.2*v+2.91*q
    neck=2.4-3.38*sw-.92*sc+4.06*light
    view=.5+glance-3.5*light
    move=vr([-.117+.017*sw+.071*reach,-.409-.007*sc+.035*q-.099*reach-.051*e,1.204+.006*sc-.031*sw-.064*q+.227*reach+.021*e])
    tool=vr([17.2+sc-18.*reach+4.*q-3.*e,7.2+.26*glance-6.2*reach,-7.2+sw*1.4+5.4*reach+8.6*q])
    left=vr([.265+.009*sc-.043*v,-.209-.023*sw-.187*v,1.017-.013*sc-.019*sw-.03*q+.245*v])
    lf=vr([-14.-24.*v,-2.-11.*v,-22.-26.*v])
    hand=.41+.12*v;lag=29.+7.*sc
    impact=jet=0.
    boots={}
    for side,sign in SIDE.items():boots[side]=[vr([sign*.17,.04-.052*sign,.1368]),0.,sign*6.]
    if name in ('D17PaceL','D17PaceR'):
        # Two timed sole lifts under a single 52 cm hip translation.
        towards=1. if name.endswith('L') else -1.
        centre=ease(f,.074,.922)
        lean=bump(f,.014,.151,.483)-bump(f,.513,.79,.98)
        step1=bump(f,.123,.281,.55)
        step2=bump(f,.455,.698,.891)
        brace0=bump(f,0.,.126,.34)+.824*bump(f,.274,.48,.674)+.831*bump(f,.669,.846,1.)
        lift=bump(f,0.,.482,1.)
        hip+=vr([-.035*lean*towards,.024*brace0+.018*lift,-.129*lift-.051*brace0])
        yaw+=(-5.3*step1+3.73*step2)*towards
        tilt+=6.57*lift+3.77*brace0
        sway+=(-4.*lean+1.83*lift)*towards
        neck+=1.79*lift+1.32*lean
        view+=towards*(9.35*bump(f,0.,.211,.67)-1.67*step2)
        move+=vr([.046*lean*towards,-.046*lift,-.133*lift-.049*brace0])
        tool+=vr([3.47*lean,towards*(6.3*step1-2.3*step2),-2.4*lean])
        left+=vr([.073*step1+.026*step2,-.043*step1-.058*step2,-.114*lift-.04*brace0])
        lf+=vr([-6.31*step2,9.4*step1,3.92*lean])
        for side,sign in SIDE.items():
            lead=sign==towards
            foot=boots[side][0]
            u=ease(f,.126,.528)if lead else ease(f,.479,.87)
            arc=step1 if lead else step2
            foot+=vr([towards*.52*(u-centre),(.021 if lead else -.035)*arc,0.])
            oa=sign*(6.+8.6*arc)
            turn=-3.2*arc if lead else 7.39*arc
            foot[2]=.00075-(SOLES[side]@(RZ(rad(oa))@RX(rad(turn)))[2]).min()+.077*arc
            boots[side]=[foot,turn,oa]
    if react:
        # Two distinct recovery speeds. No instant full-body inversion between repeated impacts.
        shock,jet,brace,trail=path(f,(0.,0.,0.,0.,0.),(.084,.37,.83,.04,.03),(.176,1.,1.,.36,.26),(.32,.72,.49,.87,.82),(.51,.16,-.12,.56,1.),(.74,-.1,-.05,.16,.34),(1.,0.,0.,0.,0.))
        impact=shock
        amp=1.52 if heavy else 1.
        hip+=vr([-.034*d*shock,.051*brace,-.098*brace-.015*shock])*amp
        tilt+=(-13.4*shock+13.*brace)*amp
        sway+=d*(-9.27*shock+2.46*trail)*amp
        yaw+=d*(12.*jet-2.1*trail)*amp
        neck+=(-9.1*jet+16.*brace)*amp;view-=d*(9.66*jet+6.04*trail)
        move+=vr([-.043*shock-.024*d*trail,.042*shock-.04*brace,.061*jet-.142*trail])*amp
        tool+=vr([-10.74*jet+9.22*trail,8.1*d*jet,17.14*d*shock])*amp
        left+=vr([.029*jet+.027*trail,-.117*brace,.084*shock-.071*trail])*amp
        lf+=vr([-15.1*shock,11.7*jet,-8.3*trail])
        hand+=.23*brace
    if fall:
        # Arrest first, stagger back, slide, brace and settle onto the lower pad.
        hip=path(f,(0.,.008,.015,.92),(.065,.014,.028,.906),(.16,-.015,.076,.856),(.255,-.032,.124,.739),(.376,.011,.214,.518),(.494,.048,.367,.199),(.531,.049,.405,.154),(.589,.058,.431,.202),(.688,.067,.444,.168),(.79,.073,.449,.179),(1.,.076,.451,.171))
        hip[2]-=.034*ease(f,.368,.522)+.004*ease(f,.83,1.)
        hip[2]-=.011*bump(f,.71,.795,.982)
        tilt,yaw,sway,neck,view=path(f,(0.,6.7,-3.,.96,2.4,.5),(.104,-7.4,-9.5,-6.,-4.,9.),(.21,9.,-4.6,-4.4,2.7,12.),(.39,29.2,8.,-2.,19.,2.),(.528,20.,3.,8.,33.,-4.),(.655,-2.,-8.,10.,6.,-5.),(.831,24.,-7.,22.,44.,-6.),(1.,21.8,-9.6,20.8,47.,-13.))
        # Each boot slides separately. Its contact point is recomputed from the sole hull.
        for side,sign in SIDE.items():
            l=side=='l'
            slip=ease(f,.284 if l else .26,.727 if l else .625)
            roll=ease(f,.38 if l else .457,.734 if l else .677)
            hop=bump(f,.12,.221,.33)if not l else 0.
            foot=boots[side][0]
            foot+=vr([sign*(.107 if l else .095),-.217 if l else -.173,0.])*slip
            foot[1]+=.105*hop
            boots[side]=[foot,-(26. if l else 16.)*roll,sign*(6.+(16. if l else 19.)*roll),hop*.052]
        move=hip+path(f,(0.,-.125,-.424,.284),(.14,-.223,-.34,.348),(.286,-.349,-.41,.314),(.402,-.514,-.416,.257),(.553,-.611,-.222,.167),(.676,-.502,-.155,.049),(.808,-.468,-.157,.016),(.911,-.461,-.146,-.026),(1.,-.457,-.151,-.04))
        tool=path(f,(0.,17.2,7.2,-7.2),(.164,-1.,-1.,17.),(.397,31.,-11.,19.),(.517,15.,-18.,42.),(.706,14.,-16.,41.),(1.,21.,-20.,44.))
        left=hip+path(f,(0.,.257,-.224,.097),(.115,.321,-.242,.163),(.295,.531,-.251,.214),(.437,.639,-.142,.272),(.536,.545,-.104,.365),(.66,.413,-.173,.441),(.833,.369,-.221,.412),(1.,.358,-.244,.381))
        lf=path(f,(0.,-14.,-2.,-22.),(.21,-6.,9.,-4.),(.48,17.,18.,-41.),(.65,11.,13.,-26.),(1.,-48.,13.,-41.))
        # Follow the bound knee pad as the gloved palm comes down.
        left[2]+=flow(f,[(.725,0.),(.773,.0051),(.8,.0188),(.84,.0346),(.899,.046),(.96,.056),(1.,.0588)])
        hand=.41+.06*ease(f,0.,.087)-.218*ease(f,.11,.5)
    if air:
        x=ease(f,.06,.714);y=bump(f,.05,.28,.72)
        hip+=vr([.025*x,.018*x,-.034*x]);tilt-=11.32*y+2.*x;neck+=13.*x-10.*y;view+=18.*x;sway-=7.22*x
        left+=vr([.178*x,-.064*y,.215*x])
        move+=vr([-.133*x,.071*x,.07*x]);tool+=vr([-8.*y,7.*x,28.*x])
        for side,sign in SIDE.items():
            boots[side][0]+=vr([.049*sign,.188-.13*sign,.176-.124*sign])*x
            boots[side][1]+=23.*x
    if fall:
        if settle:
            from settle_pose import settle_target
            hip,tilt,yaw,sway,neck,view,move,left,tool,lf=settle_target(
                settle,f,boots,hip,tilt,yaw,sway,neck,view,move,left,tool,lf)
        # Additional rotation at the pelvis lets the legs fold without stretching the spine.
        p.set('root',I,vr([0.,0.,0.]));p.set('pelvis',RZ(rad(.22*yaw*ease(f,0.,.16)))@RX(rad(.19*tilt-32.*ease(f,.285,.57)))@RY(rad((.15+.05*ease(f,0.,.12))*sway)),hip)
        for n,w in [('spine_01',.46),('spine_02',.74),('spine_03',1.)]:p.set(n,RZ(rad(yaw*w))@RX(rad(tilt*w))@RY(rad(sway*w)))
        if settle:
            from settle_pose import support
            support(p,settle,hip,f,tilt,yaw,sway)
        p.set('neck_01',RZ(rad(.5*(yaw+view)))@RX(rad(.5*(tilt+neck)))@RY(rad(sway*.75)))
        p.set('head',RZ(rad(view))@RX(rad(neck))@RY(rad(sway*.6)))
    else:p.core(hip,rad(tilt),rad(yaw),rad(sway),rad(neck),rad(view))
    for side,sign in SIDE.items():
        foot,turn,outer=boots[side][:3]
        sole=RZ(rad(outer))@RX(rad(turn))
        if fall:foot[2]=blend(.1368,.00068-(SOLES[side]@sole[2]).min(),ease(f,.06,.16))+boots[side][3]
        p.leg(side,foot,sole,[sign*(.21+.28*ease(f,.27,.57)*fall),-1.,.061+.27*ease(f,.27,.57)*fall])
    pitch,turn,roll0=tool
    D=RZ(rad(turn))@RY(rad(roll0))@RX(rad(pitch))
    right=D@RAKE@RZ(rad(27.))@grip_frame('r')
    w=barq.copy();w[16:21]=blend(CONTACT_THUMB[0],CONTACT_THUMB[1],.224)
    def within(side,point,protract,lift):
        p.shoulder(side,protract,lift)
        p.set('upperarm_'+side)
        org=p.pos['upperarm_'+side]
        size=sum(np.linalg.norm(p.b[k+'_'+side]-p.b[g+'_'+side])for k,g in [('upperarm','lowerarm'),('lowerarm','hand')])
        delta=point-org;radius=np.linalg.norm(delta)
        cap=size*.972;band=.037
        if radius<cap-band:return point
        length=cap-band*math.exp(-(radius-cap+band)/band)
        return org+delta*(length/radius)
    wrist=within('r',move-right@w[21:24]*.001,.19+.064*reach,.067+.041*v)
    def pose_r():p.arm('r',wrist,right,w,pole=[-.711-.18*reach-.13*jet,.23,-1.],reaching=.19+.064*reach,raise_arm=.067+.041*v)
    pose_r()
    bend=p.info['wrist_bend_r']
    if bend>36.:
        # Transport the rigid prop together with the glove as the upper limb folds.
        theta=(bend-36.)/bend*ease(bend,36.,52.)
        delta=amount(I,swing(right[:,0],wrist-p.pos['lowerarm_r']),theta*.858)
        D=delta@D;right=delta@right
        pose_r()
    move=wrist+right@w[21:24]*.001
    if fall and f>.56:
        base=(BOTTOM@D[2]).min()+move[2]
        # Let the weight settle into a solid contact for the last ten frames.
        if base<.016:
            delta=(.016-base)**2/.054 if base>-.011 else .0025-base
            move[2]+=delta;wrist[2]+=delta;pose_r()
    left=within('l',left,.125+.131*v,.063+.013*v)
    turn,tilt,bank=lf
    G=RZ(rad(turn))@RX(rad(tilt))@RY(rad(bank))@grip_frame('l')
    lower=ease(f,.44,.866)if fall else 0.
    if fall:
        tangent=norm(vr([.028,-1.,-.254]))
        across=radial(tangent,-X)
        hang=np.column_stack([tangent,across,np.cross(tangent,across)])
        G=amount(G,hang,lower)
        hand=blend(hand,.202,lower)
    fingers=loose(barq,hand,lag,'l')
    target_pole=vr([.62+.18*v,.11+.223*lower if settle==1 else .11,-1.+(.79*lower if settle==1 else 0.)])
    if settle==2:target_pole=blend(target_pole,vr(pole2),ease(f,.266,.561))
    p.arm('l',left,G,fingers,pole=target_pole,reaching=.125+.131*v,raise_arm=.063+.013*v,follow=.743*(1.-lower)+(.815*lower if settle else 0.))
    p.info.update(tool=move.tolist(),tool_axis=D.tolist(),pod=left.tolist(),pod_axis=G.tolist())
    p.finish()
    if fall and settle:
        from settle_pose import plant_ground
        plant_ground(p,f,settle)
    return p
def clips(names=LEN):
    return {k:[frame_at(k,j)for j in range(LEN[k]+1)]for k in names}
if __name__=='__main__':
    for label,data in clips().items():
        print(label,len(data))
        for b in ['foot_r','foot_l','hand_l','hand_r']:
            a=np.array([p.err[b]*1000 for p in data])
            if max(abs(a))>.03:print(b,'reach err',np.where(np.abs(a)>.03)[0].tolist(),round(max(abs(a)),1))
        print('bend',*[round(max(p.info['wrist_bend_'+s]for p in data),2)for s in ['r','l']])
