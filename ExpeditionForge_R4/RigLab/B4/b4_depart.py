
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
                  *([(0.,-172.,12.,-39.6),(.175,-125.,16.,-38.9),(.277,-97.,28.,-30.1),(.363,-62.,59.,-24.),(.457,-27.,72.,-10.2),(.536,5.,70.,-6.2),(.633,13.1,61.,-11.7),(.72,heel()[0],heel()[1],heel()[2])]if h>0 else
                    [(0.,-160.,46.,-39.6),(.206,-141.4,46.,-39.9),(.33,-109.,52.7,-30.1),(.431,-79.,61.2,-19.6),(.545,-47.,71.,-12.4),(.638,-27.4,65.,-10.3),(.747,-14.2,58.7,-16.4),(.804,-heel()[0],heel()[1],heel()[2])]))
        toe_pitch=f(t,[(.1,2.),(.303,8.3 if h<0 else -7.),(.517,-7.4),(.758,heel()[3])])
        foot_to(p,n,foot,toe_pitch,ctx)
        if t<.722:
            phase=e(t,.526 if h>0 else .472,.722)
            w=p.pos['pelvis']+array([h*.365,-.179,.13])
            target=railgrip(n);g=m.amount(palm(n,37.,.7,-37.),target[1],phase)
            q=lerp(free_grip(target[2]),target[2],phase)
            lift=sin(phase*pi)
            wristtarget=lerp(w,target[0],phase)+cm([2.0*h*lift,2.46*lift,14.81*lift])
            pole,reach,lift0=railparams(h)
            anatom(p,n,(wristtarget,g,q),array(pole)+array([4.6*lift,0.,4.*lift]),reach,lift0)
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
        seated_legs(p,heel())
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
            *([(2.475,heel()[0],heel()[1],heel()[2]),(2.69,heel()[0],heel()[1],heel()[2]),(2.84,13.,66.,-8.),(3.025,1.,75.,11.5),(3.234,-31.,69.,17.4),(3.532,-77.,46.,18.),(3.83,-123.,41.,19.4),(4.288,-183.,38.,15.)]if h>0 else
              [(2.475,-heel()[0],heel()[1],heel()[2]),(2.59,-heel()[0],heel()[1],heel()[2]),(2.727,-26.,65.,-12.7),(2.943,-48.,69.,3.1),(3.116,-72.,55.,8.1),(3.48,-118.,26.3,12.9),(3.91,-171.,2.,19.3),(4.288,-196.,2.,19.)]))
        foot_to(p,n,foot,f(t,[(2.475,heel()[3]),(2.68,heel()[3]),(2.927,13.2),(3.52,17.2),(4.288,7.)]),ctx)
        q=e(t,2.515 if h>0 else 2.621,2.936 if h>0 else 3.072)
        on=railgrip(n)
        w=ctx[1].T@(on[0]-ctx[0])
        w=lerp(w,p.pos['pelvis']+array([h*.416,-.278,.238]),q)+cm([h*2.6,-6.,12.])*sin(pi*q)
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

