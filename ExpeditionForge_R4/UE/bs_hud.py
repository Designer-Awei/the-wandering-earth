"""A single uncluttered sight for the seat; minimal identification strokes in free EVA."""
from storyhud import *
from rv_marks import dispatch as r,pose
from response_hud import symbol
from sector import vars0,isvalid,RAIDER,actorpos
import bastion_plan as plan
SHEET=GAME+'/T_PS_Battery'; BOX=read(B/'Apogee/Optics/layout.json')
ARM=P('OnBastion');FIRE=r('BastionCharging');HIT=r('BastionHitAge');N=r('BastionCount');READY=r('BastionTracked')
RANGE=r('BastionDistance');RW=P('RaidWave');LEFT=P('ShieldLoss');KIND=r('BastionClass')
SEA=color(.48,.932,1.,.892);HOT=color(1.,.61,.313,1.);DARK=color(.007,.011,.017,.84)
def icon(n,x,y,z=1.,hue=Paper):
    a=BOX[n];w,h=a['wh']
    return user('DrawTexture',ref(SHEET),xx(x),yy(y),sc(w*z),sc(h*z),*a['uv'],hue,q('BLEND_Translucent'),1.,False,0.)
def center(n,x,y,z=1.,hue=Paper):
    w,h=BOX[n]['wh']
    return icon(n,addx(x,-w*z*.5),addy(y,-h*z*.5),z,hue)
def bindvars(p):
    vars0(p,'BlueMarks RedMarks EscortsInRange','Fire control',INT,0)
    vars0(p,'PreviousBlueX PreviousBlueY PreviousRedX PreviousRedY','Fire control')
def transponder(ally):
    a='Blue'if ally else'Red';count=a+'Marks';items=[]
    for i in range(1,9):
        name='Eva'+a+str(i);unit=a.lower()+str(i);actor=r(name)
        def f(k):return call(plan.SQUAD+'.'+k,unit)
        items+=[iff(both(isvalid(actor),lt(me(count),3 if ally else 4)),[
            bind(unit,cast(plan.SQUAD,actor)),
            iff(both(f('MarkVisible'),inv(f('Dormant'))),[put('TagPoint',f('Indicator')),user('Mark'+a+'Suit')])])]
    x=me('Previous'+a+'X');y=me('Previous'+a+'Y')
    return [pilotfn('Locate'+a,put(count,0),put('Previous'+a+'X',-600.),put('Previous'+a+'Y',-600.),*items),
        pilotfn('Mark'+a+'Suit',*pose(me('TagPoint')),
            bind('away',either(gt(ab(minus('px',x)),sc(36.)),gt(ab(minus('py',y)),sc(28.)))),
            bind('focus',either(gt('distX',sc(44.)),gt('distY',sc(51.)))),
            iff(both('visible','away','focus',lt('range',10768.),gt('range',251.),either(inv(ARM),both(lt('py',midy(12.)),gt('distX',sc(182.))))),[
                symbol(a,'px',addy('py',-8.),choose(ARM,.657,.816),color(1.,1.,1.,choose(ARM,.47,.886))),
                center(a,'px',addy('py',-8.),.872 if ally else .966,color(1.,1.,1.,choose(ARM,.64,.985))),
                put('Previous'+a+'X','px'),put('Previous'+a+'Y','py'),increment(count)]) )]
def ship():
    return pilotfn('TrackMagazine',*pose(r('VanguardHotspot')),
        bind('off',clamp(div(1196116.,'range'),64.,177.)),
        bind('lift',choose(ARM,plus('off',mul(132.,P('BastionScope'))),'off')),
        bind('top',clamp(minus('py',sc('lift')),sc(231.),yy(-143.))),
        iff(both('visible',inv(both(ARM,either(FIRE,r('BastionAirborne')))),either(inv(ARM),lt('py',midy(124.)))),[
            center('Contact','px','top',.86),
            iff(either(ARM,both(lt('distX',sc(216.)),lt('distY',sc(231.)))),[
                center('Carrier','px',addy('top',-36.),1.074),
                box(addx('px',-47.),addy('top',-21.),94.,4.,DARK),
                box(addx('px',-46.),addy('top',-20.),mul(92.,r('VanguardHP')),2.,Error)])]))
def mooring():
    # Project and clamp once. When a marker is behind or to the side, put the
    # amber handhold on a safe screen edge until the player faces the bracket.
    return pilotfn('GunApproach',
        *pose(P('BastionHandle')),
        bind('toward',dot('axis',right(me('TagFrame')))),
        bind('above',dot('axis',up(me('TagFrame')))),
        bind('behind',lt('ahead',.036)),
        bind('x0',clamp(choose('behind',choose(gt('toward',0.),xx(-145.),xx(145.)),'px'),sc(135.),xx(-135.))),
        bind('y0',clamp(choose('behind',minus(midy(),sc(mul('above',213.))),'py'),sc(165.),yy(-217.))),
        iff(P('BastionNear'),[
            icon('Press',mid(-135.5),midy(136.)),*number(m('Conv_IntToDouble',N),mid(90.),midy(144.),1,.627,Warn)],
            [center('Seat','x0','y0',.879),
             icon('StationMark',addx('x0',-83.5),addy('y0',19.)),
             *number(mul(.01,P('BastionRange')),addx('x0',8.),addy('y0',24.),3,.414,Paper),
             iff(both(lt(P('TimeOutside'),11.),lt(P('BastionVisits'),1),lt(P('Zoom'),.42)),
                center('FindSeat',mid(),yy(159.))) ]))
def taglayer():
    return pilotfn('ShipboardIFF',
        iff(both(eq(STEP,7),inv(P('FleetOver')),ge(RW,1)),[
            iff(both(r('VanguardOpen'),eq(RW,r('VanguardWave'))),user('TrackMagazine')),
            iff(inv(both(ARM,either(r('BastionAirborne'),FIRE,lt(HIT,1.15)))),[user('LocateRed'),user('LocateBlue')])]),
        iff(P('BastionOffered'),user('GunApproach')))
def footprint():
    # Match SplashGroup's class / wave / radius tests at the current instant.
    # Read live contacts only when the player is actually sizing up a strike.
    rows=[]
    for j in range(1,6):
        k='sweep'+str(j);unit='vessel'+str(j)
        def spec(field):return call(RAIDER+'.'+field,unit)
        rows.extend([bind(k,r('Contact'+str(j))),
            iff(isvalid(k),[bind(unit,cast(RAIDER,k)),
                iff(both(eq(spec('Squadron'),RW),spec('Targetable'),inv(spec('Dormant')),
                    lt(spec('Design'),4),lt(vsize(minus(actorpos(k),r('VanguardSpot'))),plan.CONVOY_RADIUS)),
                    increment('EscortsInRange'))])])
    return pilotfn('CountEscorts',put('EscortsInRange',0),*rows,
        icon('Escort',-231.,157.),
        *number(m('Conv_IntToDouble',me('EscortsInRange')),-118.,163.,2,.49,Warn))
def info():
    def txt(name):return icon(name,52.,76.)
    def status(name,tint0=Paper):return icon(name,-126.,-121.,1.,tint0)
    def display(name):return icon(name,-216.,121.)
    def mark(t):return center(t,mid(),yy(156.))
    ready=r('BastionRunning');post=r('BastionAirborne')
    caption=branch([(eq(RW,4),txt('Complete')),(both(ist(RW,[1,2]),inv(P('ThreatActive'))),txt('Cleared')),(inv(P('ThreatActive')),txt('Hold')),
        (eq(RW,1),txt('Sweep')),(eq(RW,2),txt('Push')),(lt(LEFT,3),txt('Feed'))],txt('Heart'))
    tracking=branch([(eq(KIND,1),display('Big')),(eq(KIND,3),display('Troop')),
        (eq(KIND,4),display('Lance')),(both(eq(KIND,5),lt(LEFT,3)),display('Blind')),
        (eq(KIND,5),display('Breach')),(eq(KIND,6),display('Cap')),(eq(KIND,7),display('Wing'))],display('Little'))
    alerts=branch([(both(r('BastionLast'),lt(HIT,1.57),P('FleetOver')),mark('Down')),(P('FleetOver'),mark('Leave')),(both(lt(HIT,1.72),r('BastionBurst'),ge(LEFT,3)),mark('Broken')),
            (both(lt(HIT,1.682),eq(r('BastionPayload'),1),gt(r('BastionScore'),0)),mark('Forge')),
            (both(eq(N,0),gt(HIT,1.42),inv(post)),mark('Over')),
            (both(r('BastionNoLock'),ready,inv(READY)),mark('Abort')),
            (both(eq(RW,3),lt(LEFT,3),lt(P('RaidAge'),10.71),gt(P('RaidAge'),4.75),gt(N,0),inv(FIRE),inv(post)),iff(gt(N,1),mark('NodeHelp'),mark('Reserve')))],
            iff(both(gt(N,0),lt(P('BastionAge'),5.17),le(RW,2),inv(READY),inv(FIRE),gt(r('BastionElapsed'),4.6)),mark('NearScreen')))
    return pilotfn('GunMeter',icon('Station',36.,28.),caption,icon('Controls',-433.,28.),
        iff(both(gt(RW,0),le(RW,3)),[*number(fInt('RaidWave'),242.,75.,2,.573,Warn),box(282.,82.,1.,14.,Fog),*number(3.,293.,75.,2,.573,Fog)]),
        icon('Supply',-300.,-128.),
        *number(m('Conv_IntToDouble',N),-287.,-98.,1,.98,Paper),
        *(iff(ge(N,i+1),icon('Slug',-178.+25.*i,-84.))for i in range(plan.LIMIT)),
        branch([(post,status('Flight',SEA)),(FIRE,status('Primed',HOT)),(eq(N,0),status('Clear',Error)),(gt(r('BastionReload'),.001),status('Recover',Fog))],status('Armed',Tide)),
        box(-282.,-47.,229.,2.,color(.095,.23,.331,.73)),
        iff(gt(N,0),box(-282.,-47.,mul(229.,r('BastionCycling')),2.5,Warn)),
        icon('Range',-231.,83.),iff(READY,[tracking,*number(mul(.01,RANGE),-129.,88.,3,.48,Warn)],
            [display('Open'),*[box(-126.+15.*j,101.,10.,2.,Fog)for j in range(3)]]),
        iff(both(READY,eq(KIND,1),r('VanguardOpen'),eq(r('VanguardWave'),RW),inv(post),gt(N,0)),user('CountEscorts')),
        alerts,
        iff(either(lt(P('WoundAge'),.89),lt(P('Life'),29.)),user('Knock')),
        iff(lt(P('Life'),99.),user('SuitReadout')),
        iff(both(gt(r('BastionComms'),0),eq(P('VoiceCode'),0)),iff(eq(r('BastionComms'),1),
                center('StationCall',mid(),yy(-48.)),center('LastCall',mid(),yy(-48.)))))
def optics():
    flare=r('BastionFlash')
    wind=r('BastionCharge')
    # Converge from the outside, preserving the line of sight to the magazine.
    def text0(key):return center(key,mid(),midy(114.))
    fill=[]
    for sign in (-1.,1.):
        for i in range(9):
            x=-92.+10.*i if sign<0 else 84.-10.*i
            y=87. if i%3==0 else 89.
            fill.extend([box(mid(x-1.),midy(y-1.),10.,96.-y,DARK),
              box(mid(x),midy(y),8.,94.-y,color(choose(ge(wind,(i+.2)/9.),.99 if i>=6 else .32,.18),
                  choose(ge(wind,(i+.2)/9.),.82 if i>=6 else .94,.249),
                  choose(ge(wind,(i+.2)/9.),.44 if i>=6 else 1.,.29),.946))])
    return pilotfn('BatterySight',
        bind('stroke',color(1.,.746,.413,mix(1.,.39,flare))),
        bind('flick',color(.828,.981,1.,mix(.913,.319,flare))),
        iff(both(inv(r('BastionAirborne')),gt(HIT,.59)),center('Aim',mid(),midy(),.932,'flick')),
        iff(both(READY,inv(r('BastionAirborne')),gt(HIT,.59)),[
            bind('(u v distance)',m('BreakVector',user('Project',r('BastionMark'),True))),
            iff(both(gt('u',sc(77.)),lt('u',xx(-77.)),gt('v',sc(91.)),lt('v',yy(-109.))),[
                iff(FIRE,center('LockSmall','u','v',1.146,'stroke'),center('LockWide','u','v',1.036,'stroke'))])]),
        iff(FIRE,[*fill,
            branch([(lt(wind,.32),text0('Clutch')),(lt(wind,.787),text0('Boost'))],text0('Arrest')),
            *number(least(99.,mul(wind,101.)),mid(16.),midy(104.),2,.427,Warn)]),
        iff(both(gt(r('BastionScore'),0),lt(HIT,1.376),inv(r('BastionAirborne'))),[
            iff(both(ge(HIT,.139),lt(HIT,.492)),center('Hit',mid(),midy(),1.,Paper)),
            iff(gt(HIT,.286),[icon('Tally',mid(-67.),midy(111.)),*number(m('Conv_IntToDouble',r('BastionScore')),mid(23.),midy(115.),2,.526,Warn)])]))
def battery():
    return pilotfn('Emplacement',
        iff(both(gt(P('BastionAge'),.67),inv(P('BastionLeaving'))),[
            user('Affiliations'),user('GunMeter'),
            iff(inv(P('FleetOver')),user('BatterySight')),
            iff(P('FreezePose'),pad('LockCam',mid(),yy(111.)),iff(P('IsSlow'),pad('SlowMotion',mid(),yy(111.))))]))
def funcs():return [*transponder(True),*transponder(False),ship(),mooring(),taglayer(),footprint(),info(),optics(),battery()]
