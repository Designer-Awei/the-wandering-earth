"""Mechanical demonstration only. All positions in metres, rotations are UE degrees."""
from film_rig import *
def materials(take):
    return ['Diagnostic','Fault','Embers','VeilCloud','Stratos','Stratum','Apricot','Cumulus','Streamers','Condensate','DustMotes']
def altitude(r,h,position=0.):
    r.scalar('Stratos','Height',h)
    r.scalar('Stratum','Height',h)
    r.scalar('VeilCloud','Opacity',.881*(1.-fade(.28,.896,h)))
    # The rail works in 12 m lengths. Never move the car, player or physics origin.
    # The wrap is outside the theatre of action, on the far span of each track.
    for s in (-1,1):
        for j in range(-7,8):
            k=f'Mag_{s}_{j}'
            z=(j*12.-position+90.)%180.-90.-3.4
            r.relative(k,p=(*r.p[k][:2],z))
    for i in range(32):
        k=f'Bank_{i:02d}'
        r.delta(k,dp=(h*.781,.091*i,-139.*h*h))
def lock(r,amount):
    for j in range(2):
        for s in (-1,1):
            r.delta(f'Lock_{s}_{j}',dp=(0.,-.591*s*amount,0.))
def docking(r,t):
    settle=fade(.464,.771,t)
    close=fade(.773,.861,t)
    done=fade(.818,.864,t)
    align=1.-fade(.359,.617,t)
    sway=1.-fade(.599,.714,t)
    yu=.678*(1.-fade(.031,.521,t))
    pu=(1.451-.096*align,-1.417+yu,.831+(1.-settle)*1.657+.057*sin(t*5.73)*sway)
    # Body reaches the vertical approach line before the feet descend.
    r.relative('N6',p=pu,r=(2.08*sin(t*7.19)*sway,4.31*cos(t*3.71)*sway,6.117*sin(t*8.3)*sway))
    r.delta('Sensor',dr=(7.41*sin(t*8.11)*sway,14.2*sin(t*6.47)*sway,0.))
    r.relative('Plug',r=(0,0,37.6*fade(.437,.723,t)+4.15*sin(t*8.89)*sway))
    for s in (-1,1):
        r.delta(f'Shoe_{s}',dp=(0.,-.144*s*close,0.))
    r.scalar('Diagnostic','Secured',done)
    r.scalar('Fault','Alarm',1.-done)
    r.scalar('Embers','Alarm',1.-done)
    r.light('LockIndicator',12.21*(1.-done))
    for d in (-1,1):
        r.light('Hazard_'+str(d),(.251+.749*(.5+.5*sin(41.*t+.653)))*56.*(1.-done))
    return settle
def pose(r,take,t):
    q=timing(t,.517)
    w=fade(.129,.68,t)
    r.delta('Washer',dp=(-.184*q,.235*q,-.214+.457*w),dr=(67.*q,81.*q,121.*q))
    if take=='LFT-01':
        altitude(r,.366+.331*q,188.*q)
        r.delta('N6',dp=(-.141*q,1.41-.967*q,-.195+.171*sin(q*4.07)),dr=(3.471*q,-7.82+9.441*t,4.71*sin(4.913*t)))
        r.cam('Transit',curve(r.view('Bridge'),r.view('Transit'),r.view('Horizon'),q))
    elif take=='LFT-02':
        v=fade(.043,.29,t)
        amount=max(.0,(t-.271)/.729)**1.61
        lock(r,v)
        altitude(r,.261+.186*amount,122.*amount)
        start=((2.677,-6.935,.911),(-.48,-7.187,.481),58.9,4.36)
        drag=((8.517,-11.479,3.89),(-.51,-7.57,2.119),64.,-2.787)
        high=((21.84,-18.07,8.03),(-.12,-.853,2.973),56.37,-7.713)
        r.cam('Wedge',curve(start,drag,high,.144*t+.856*fade(.16,1.,t)))
    elif take=='LFT-03':
        altitude(r,.033+.951*q,327.*q*q+.763*t)
        lock(r,1.)
        a=((5.021,.928,1.073),(103.,-7.,-16.31),88.,-21.)
        b=((8.714,.531,1.44),(106.,-11.63,-14.18),91.,-13.3)
        c=((12.73,-1.319,2.03),(105.,-7.713,-17.7),103.,-4.43)
        r.cam('Blue',curve(a,b,c,q))
    elif take in ('LFT-04','LFT-08'):
        s=docking(r,t)
        altitude(r,.538+.089*t,88.*q)
        if take=='LFT-04':
            a=((-1.62,1.403,2.637),(1.421,-.377,2.209),58.,-6.12)
            b=((-1.01,.166,1.211),(1.439,-1.076,1.489),63.,3.71)
            c=((-1.043,-1.263,.81),(1.451,-1.417,.699),74.6,1.732)
            start,aim_at,fov,roll=curve(a,b,c,q)
            target=(1.432,-.672-.745*fade(.046,.563,t),2.118-1.508*s)
            r.cam('N6',(start,target,fov,roll))
        else:
            a=((-2.556,1.476,1.443),(1.681,-.611,1.91),84.,3.13)
            b=((-1.441,1.476,.877),(1.483,-.801,2.878),81.,-3.147)
            c=((-1.276,1.173,.797),(1.35,-1.241,.713),62.,-.314)
            p,d,f,rot=curve(a,b,c,q)
            r.cam('Slot',(p,(d[0],d[1],1.932+.471*sin(4.31*t)*(1.-s)-1.441*s),f,rot))
    elif take in ('LFT-Port','LFT-Survey','LFT-Pylon'):
        track=q-.528
        r.delta('Surveyor',dp=(19.317*track,3.781*track,65.631*track),dr=(6.51*track,4.917*track,-6.33*track))
        if take=='LFT-Port':r.cam('Departure',curve(r.view('Apex'),r.view('Departure'),r.view('Survey'),q))
        elif take=='LFT-Survey':r.adjust('Contrails',position=(38.*q,-23.*q,11.*track),target=(19.31*track,3.781*track,61.7*track),droll=-7.61*q)
        else:r.cam('Torus',mix(r.view('Torus'),r.view('Girders'),.6*q))
    elif take=='LFT-Hatch':
        gap=fade(.19,.937,t)
        for s in (-1,1):r.delta(f'Entry_{s}',dp=(0.,s*1.211*(1.-gap),.0))
        r.adjust('Aft',position=(-2.961*q,.456*t,-.412*t),target=(.0,-.34*q,.237*t),dfov=-26.*q)
    elif take=='LFT-Float':
        altitude(r,.251+.558*q,214.*q)
        r.cam('Release',mix(r.view('Release'),r.view('Grip'),q))
    else:raise KeyError(take)
