"""Node-calibrated 07A passages. Native Traveller variables drive time and the seat drives root motion."""
from b4_anchor import *
import relaxed
e=m.ease;s=m.s;f=m.flow
lerp=lambda a,b,t:a+(b-a)*t
array=np.array
def flow(t,*keys):return array([f(t,[(row[0],row[j])for row in keys])for j in range(1,len(keys[0]))])
def cm(q):return array(q)*SWAP*.01
def wrist(q):return array(q)*SWAP*100
def blend(a,b,t):
    if t<1.e-6:return a
    if t>1.-1.e-6:return b
    p=m.Pose(*m.SAMPLES)
    for n in BONES:
        u=PAR[n]
        if u:
            ap=a.orient[u];bp=b.orient[u]
            q=p.orient[u]@m.amount(ap.T@a.orient[n],bp.T@b.orient[n],t)
        else:q=m.amount(a.orient[n],b.orient[n],t)
        pt=lerp(a.pos[n],b.pos[n],t)if n in ('pelvis','root','foot_ik_l','foot_ik_r','knee_pt_l','knee_pt_r')else None
        p.set(n,q,pt)
    return p.finish()
def free_grip(base,openlevel=1.):
    result=base.copy()
    result[:16]=lerp(base[:16],array([5.,6.,10.,5.,2.,10.,13.,8.,-.8,13.,16.,10.,-4.,19.,18.,12.]),openlevel)
    result[16:21]=lerp(base[16:21],array([8.,5.,-4.,-6.,4.]),openlevel)
    return result
def pulling(p,t):
    h=s(t)
    for n,j in m.SIDE.items():
        w,g,q=drawgrip(n,t)
        # Only the outside phalanges yield past the measured thumb and index pads.
        flex=sin(pi*h)
        q[13:16]+=array([2.75,3.22,1.83])*(flex*flex)
        q[10:12]+=array([.44,.7])*flex
        anatom(p,n,(w,g,q),*pullparams(j,t))
def pull(t):
    h=s(t)
    p=seating(lean=6.82+1.12*sin(pi*h),pitch=29.5+3.6*sin(pi*h)-1.52*h,look=-1.17*sin(pi*h),roll=.36*sin(2*pi*h))
    seated_legs(p,heel(),0.);pulling(p,t)
    return p.finish()
def seatarm(p,n,t,release=False,at=1.,gap=0.):
    # t=0 on the latch. t=1 on the outer armrest. Lift before crossing the moving bar.
    h=m.SIDE[n];t=m.sat(t)
    if t>.999999:
        anatom(p,n,railgrip(n),*railparams(h));return
    start=drawgrip(n,at);end=railgrip(n)
    v=e(t,.085,.933);arch=sin(pi*e(t,.022,.997))
    w=lerp(start[0],end[0],v)+cm([1.7*h*arch,2.31*arch+1.64*m.bump(t,.67,.824,.973),11.4*arch+gap+1.21*m.bump(t,.004,.112,.347)])
    g=m.amount(start[1],end[1],e(t,.152,.874))
    q=lerp(free_grip(start[2],e(t,.0,.24)),end[2],e(t,.463,.845))
    a,A,B=pullparams(h,at);b,C,F=railparams(h)
    wc=lerp(array(a),array(b),e(t,.2,.82))+array([1.35*arch,.28*arch,2.05*arch])
    anatom(p,n,(w,g,q),wc,lerp(A,C,v),lerp(B,F,v))
def follow_bar(p,lift):
    # The observer watches the moving arch, rolling the visor upward through the narrowest interval.
    for n,w in [('neck_01',.39),('head',1.)]:
        p.set(n,m.RX(m.rad(-w*lift))@p.orient[n])
    p.info['eye']=(p.pos['head']+p.orient['head']@array([0.,-.107,.059])).tolist()
def lock(t):
    if t<=1.e-7:return pull(1.)
    tilt=e(t,1.04,2.68)
    s0=e(t,.083,1.24)
    p=seating(lean=lerp(6.82,5.7,s0)-.22*m.bump(t,1.16,1.8,2.54),pitch=lerp(27.98,5.,e(t,.241,1.72))+.95*m.bump(t,.08,.22,.47))
    follow_bar(p,33.32*m.bump(t,.105,.528,.956))
    seated_legs(p,heel(),tilt)
    for n,h in m.SIDE.items():seatarm(p,n,(t-(.066 if h>0 else .111))/.755)
    return p.finish()
def impulse(t,k):
    return m.bump(t,k-.13,k+.037,k+.3)-.47*m.bump(t,k+.127,k+.39,k+.88)
def flight(t):
    active=e(t,.0,.75)*(1.-e(t,40.27,41.87))
    shock=sum(impulse(t,k)for k in (2.765,13.88,23.26,33.72))
    load=e(t,2.58,3.72)*(1.-e(t,10.75,16.9))+1.361*m.bump(t,2.52,2.98,3.6)+.81*m.bump(t,19.83,20.21,21.48)
    breath=sin(t*1.89)*(.92-.39*m.sat(load));pulse=sin(t*13.21+.4)*load
    floatin=e(t,33.82,36.1)
    yaw=active*(m.bump(t,4.1,7.2,12.01)*-3.73+m.bump(t,16.1,20.5,22.92)*2.66+sin(t*.78)*1.07+shock*.48)
    pitch=5.+active*(3.5*shock+2.96*load+.72*breath-.72*floatin+.23*pulse)
    p=seating(lean=5.7+active*(.158*breath-.238*load+.203*shock),pitch=pitch,look=yaw,roll=.112*shock,yaw=.11*breath*active)
    seated_legs(p,heel(),1.)
    for n,h in m.SIDE.items():
        w,g,q=railgrip(n)
        q[13:16]+=array([.76,.94,1.46])*active*(.68*load+.28*shock+floatin*(-.5)+breath*.16)
        q[9:12]+=array([-.81,-.72,-.55])*active*m.sat(load)
        pole,A,B=railparams(h)
        anatom(p,n,(w,g,q),array(pole)+array([.126*h*shock,.073*breath*active,.24*load]),A+m.rad(.079*breath*active),B-m.rad(.236*load))
    return p.finish()
def hold(t):
    theta=t*2*pi;b=sin(theta)*(1.-cos(theta))*.56
    p=seating(lean=5.7+.103*b,pitch=5.+.77*b,look=1.62*(1.-cos(theta)))
    seated_legs(p,heel(),1.)
    for n,h in m.SIDE.items():
        w,g,q=railgrip(n);q[13:16]+=array([.32,.61,.72])*b
        anatom(p,n,(w,g,q),*railparams(h))
    return p.finish()
def unplug(t):
    if t<1.e-7:return hold(0.)
    tilt=1.-e(t,0.,1.105);h=1.-e(t,1.206,1.933);k=e(t,.267,1.193);r=m.s(h)
    p=seating(lean=lerp(5.7,6.82,k)+1.12*sin(pi*r),pitch=lerp(5.,27.98,k)+1.52*(1.-r)+3.6*sin(pi*r),look=-1.17*sin(pi*r),roll=.36*sin(2*pi*r))
    seated_legs(p,heel(),tilt)
    follow_bar(p,26.9*m.bump(t,.523,.837,1.169))
    if t<1.20:
        for n,j in m.SIDE.items():seatarm(p,n,(1.162-t+(.022 if j>0 else -.011))/.785,True)
    else:pulling(p,h)
    return p.finish()


# The entry and exit clips use a moving component pivot, calculated from the same native StepIn and seat anchors
# in the Traveller. The mesh root stays at zero and the seat owns the complete pitch during recline.
def transition(t,exiting=False):
    if not exiting:
        d=s(t);p0=cm([-158.1,31.2,31.9]);p1=cm([-20.,60.2,47.]);p2=cm([0.,12.8,22.4])
        world=lerp(lerp(p0,p1,d),lerp(p1,p2,d),d)+cm([0.,0.,5.7*sin(pi*d)-82.0])
        return world*(1.-e(t,.29,.745)),m.RZ(m.rad(90.*(1.-e(t,.04,.633))))
    d=e(t,2.008,4.288);p0=cm([0.,12.8,22.4]);p1=cm([-50.7,31.4,64.9]);p2=cm([-198.4,19.6,71.7])
    world=lerp(lerp(p0,p1,d),lerp(p1,p2,d),d)-cm([0.,0.,97.])
    return world*e(t,2.454,3.804),m.RZ(m.rad(-90.*e(t,2.427,3.805)))
def ref_to_local(frame,a):
    pivot,u=frame
    return u.T@(cm(a)-pivot)
def foot_to(p,n,target,tilt,frame,heading=0.,swivel=0.):
    h=m.SIDE[n];u=frame[1]
    leg_target=ref_to_local(frame,target)
    facing=m.RZ(m.rad(90.-heading))if heading else u
    # Slight toe-out and separate knee pole preserve left/right leg identity as the pilot turns.
    orientation=u.T@facing@m.RX(m.rad(tilt))@m.RZ(m.rad(h*heel()[4]+swivel))
    p.leg(n,leg_target,orientation,pole=array([h*heel()[5],-1.,1.]))
def approach(t):
    if t<.095:return relaxed.sample('WalkFront',(.08+1.06*t)%1.)
    if t>.999999:return pull(0.)
    ctx=transition(t)
    hip=flow(t,(0.,-159.,31.2,40.),(.2,-129.,33.9,39.1),(.325,-97.,40.,42.2),(.43,-64.,45.9,50.4),(.51,-43.2,51.4,55.8),(.586,-26.,49.,53.),(.653,-11.,42.,44.),(.74,-2.,29.,31.),(.845,0.,13.1,17.4),(.909,0.,10.16,15.41),(.985,0.,10.3,15.7))
    incl=f(t,[(.04,5.1),(.31,10.8),(.47,14.3),(.64,11.7),(.79,12.7),(.973,6.82)])
    nod=f(t,[(.0,3.),(.314,8.5),(.56,10.6),(.77,17.),(.962,29.5)])
    sway=f(t,[(.1,0.),(.31,-3.2),(.475,4.21),(.64,-5.22),(.848,1.82),(.975,0.)])
    p=start(ref_to_local(ctx,hip),incl,nod,sway,f(t,[(.1,0.),(.34,9.),(.51,-5.4),(.78,-3.2),(.95,0.)]),.53*sway)
    for n,h in m.SIDE.items():
        foot=flow(t,
                  *([(0.,-172.,12.,-39.6),(.175,-125.,16.,-38.9),(.277,-97.,28.,-30.1),(.363,-62.,59.,-24.),(.457,-27.,72.,-6.6),(.536,5.,70.,-6.2),(.641,13.1,60.,-9.8),(.755,heel()[0],heel()[1],heel()[2])]if h>0 else
                    [(0.,-160.,46.,-39.6),(.206,-141.4,46.,-39.9),(.33,-109.,52.7,-30.1),(.431,-79.,61.2,-19.6),(.545,-47.,71.,-12.4),(.638,-27.4,65.,-10.3),(.747,-14.2,58.7,-16.4),(.804,-heel()[0],heel()[1],heel()[2])]))
        toe_pitch=f(t,[(.1,2.),(.303,8.3 if h<0 else -7.),(.517,-7.4),(.703,heel()[3])])
        # Lift the leading sole before the entrance-side footrest corner. No change to the supporting boot.
        if n=='l':foot[2]+=14.75000*m.bump(t,0.18100,0.32900,0.56400)
        foot_to(p,n,foot,toe_pitch,ctx)
        if t<.722:
            phase=e(t,.526 if h>0 else .472,.722)
            w=p.pos['pelvis']+array([h*.365,-.179,.13])
            target=railgrip(n);g=m.amount(palm(n,22.,-13.,-33.),target[1],phase)
            q=lerp(free_grip(target[2]),target[2],phase)
            lift=sin(phase*pi)
            wristtarget=lerp(w,target[0],phase)+cm([2.0*h*lift,2.46*lift,14.81*lift])
            pole,reach,lift0=railparams(h)
            anatom(p,n,(wristtarget,g,q),array(pole)+array([4.6*lift,0.,4.*lift]),reach,lift0,follow=.67*(1.-phase))
        else:
            # The buckle catches only after the elbows clear the two side pads.
            seatarm(p,n,(.995-t)/.273,True,at=0.)
    p.finish()
    return blend(relaxed.sample('WalkFront',(.08+1.06*t)%1.),p,e(t,.095,.338))if t<.338 else p
def rise(t):
    if t<=1.933:return unplug(t)
    if t<2.475:
        q=1.-e(t,1.934,2.406)
        p=seating(lean=6.82+4.53*e(t,2.047,2.475),pitch=lerp(29.5,14.3,e(t,2.03,2.475)),z=.157+.061*e(t,2.258,2.475),y=.103+.081*e(t,2.177,2.475))
        seated_legs(p,heel(),offset=lambda n,h:cm([0.,0.,.48*m.bump(t,2.313,2.61,2.806)]))
        for n,h in m.SIDE.items():seatarm(p,n,(t-(1.935 if h>0 else 1.966))/.437,True,at=0.)
        return p.finish()
    if t>=4.288:return relaxed.sample('Suspend',0.)
    ctx=transition(t,True)
    hip=flow(t,(2.475,0.,18.4,21.8),(2.568,-1.91,26.9,32.4),(2.737,-16.4,42.4,48.),(2.948,-42.2,53.,58.),(3.109,-69.7,53.4,61.3),(3.37,-105.9,39.6,63.6),(3.705,-149.,26.2,65.4),(4.288,-198.4,19.6,66.9))
    incl=f(t,[(2.475,11.35),(2.709,16.3),(2.91,8.5),(3.285,5.3),(3.78,9.6),(4.288,5.63)])
    nod=f(t,[(2.475,14.3),(2.83,4.7),(3.12,2.03),(3.73,6.1),(4.288,3.22)])
    p=start(ref_to_local(ctx,hip),incl,nod,4.31*m.bump(t,2.48,2.89,3.62),-5.6*m.bump(t,2.48,2.968,3.82),-12.3*m.bump(t,2.48,2.97,3.84))
    for n,h in m.SIDE.items():
        foot=flow(t,
            *([(2.475,heel()[0],heel()[1],heel()[2]),(2.69,heel()[0],heel()[1],heel()[2]),(2.84,13.,66.,-3.3),(3.025,1.,75.,11.5),(3.234,-31.,69.,17.4),(3.532,-77.,46.,18.),(3.83,-123.,41.,19.4),(4.288,-183.,38.,15.)]if h>0 else
              [(2.475,-heel()[0],heel()[1],heel()[2]),(2.55,-heel()[0],heel()[1],heel()[2]),(2.682,-25.,65.,-6.4),(2.943,-48.,69.,3.1),(3.116,-72.,55.,8.1),(3.48,-118.,26.3,12.9),(3.91,-171.,2.,19.3),(4.288,-196.,2.,19.)]))
        foot[2]+=.48*m.bump(t,2.313,2.61,2.806)
        if n=='l':foot[2]+=1.165*m.bump(t,2.606,2.702,2.839)
        foot_to(p,n,foot,f(t,[(2.475,heel()[3]),(2.68,heel()[3]),(2.927,13.2),(3.52,17.2),(4.288,7.)]),ctx)
        q=e(t,2.515 if h>0 else 2.621,2.936 if h>0 else 3.072)
        on=railgrip(n)
        w=ctx[1].T@(on[0]-ctx[0])
        w=lerp(w,p.pos['pelvis']+array([h*.416,-.278,.238]),q)+cm([h*2.6,-3.4,12.])*sin(pi*q)+cm([0.,.95,1.65])*m.bump(q,.0,.062,.235)
        g=m.amount(ctx[1].T@on[1],palm(n,1.,h*3.7,-49.),q)
        fingers=free_grip(on[2],e(q,.0,.64))
        pole,reach,lift=railparams(h)
        anatom(p,n,(w,g,fingers),lerp(array(pole),array([47.,0.,94.]),q),reach+.064*q,lift+.34*q)
    p.finish()
    return blend(p,relaxed.sample('Suspend',((t-4.288)/2.8)%1.),e(t,3.274,4.119))if t>3.274 else p
TIMING={'Board':(approach,1.,60),'Harness':(pull,1.,60),'Lock':(lock,2.8,84),'Flight':(flight,42.,1260),'Berth':(hold,1.,120),'Release':(rise,4.30,129)}
def series(k):
    fn,length,count=TIMING[k]
    return [fn(length*i/count)for i in range(count+1)]
def eventinfo(k,t):
    if k=='Board':
        return [0.,e(t,.61,.846),m.bump(t,.557,.716,.869)]
    elif k=='Harness':return [0.,1.,0.]
    elif k=='Lock':return [e(t,1.04,2.68),1.,e(t,.438,.841)]
    elif k in ('Flight','Berth'):return [1.,1.,1.]
    return [1.-e(t,0.,1.105),1.-e(t,2.435,2.819),1.-e(t,.419,.843)+m.bump(t,2.247,2.452,2.748)]

