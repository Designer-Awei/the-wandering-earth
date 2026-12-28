"""The game HUD reads live mission values. Pure Canvas commands, no widget ticking or on-screen actor scans."""
from ps_hud import *
from rg_layout import ENEMIES as DOCK_CREW
from sector import dot,normalize,right,up,forward
INK=read(D/'transit.json');SHEET0=GAME+'/T_PS_Transit'
GUIDE=read(B/'Art/Flight/survey.json');GFILE=GAME+'/T_PS_Guide'
HANDBOOK=read(B/'Art/Flight/folio.json')
def page(n,x,y):
    a=HANDBOOK[n];w,h=a['wh']
    return user('DrawTexture',ref(GAME+'/T_PS_Folio'),xx(x),yy(y),sc(w),sc(h),*a['uv'],color(1.,1.,1.,1.),q('BLEND_Translucent'),1.,False,0.)
Paper=color(1.,1.,1.,1.);Fog=color(.638,.744,.811,1.)
Tide=color(.185,.831,.713,1.);Warn=color(1.,.496,.182,1.)
Error=color(1.,.178,.07,1.);Shade=color(.004,.01,.016,.826)
P=pilot;C=P('Chapter');STEP=P('Checkpoint');CUT=P('InCut');CLK=P('CutAge')
EVA=P('InSpace');HP=P('Life');ST=P('Energy');AT=P('StatusAge')
DRIVE=P('Driving');V=P('VehicleView');PORT=P('CanSync');SIT=P('Seated')
def ch(n):return eq(C,n)
def ph(n):return eq(STEP,n)
def ci(n):return eq(P('CutID'),n)
def data(v):return INK[v]['wh']
def ink(n,x,y,z=1.,dye=Paper):
    a=INK[n];w0,h0=a['wh']
    return user('DrawTexture',ref(SHEET0),xx(x),yy(y),sc(w0*z),sc(h0*z),*a['uv'],dye,q('BLEND_Translucent'),1.,False,0.)
def centered(n,x,y,z=1.,dye=Paper):
    a,b=data(n)
    return ink(n,addx(x,-a*z*.5),addy(y,-b*z*.5),z,dye)
def pad(n,x,y,w=25.,h=11.,z=1.,dye=Paper,back=Shade):
    a,b=data(n)
    return [box(addx(x,-(a*z+w)*.5),addy(y,-(b*z+h)*.5),a*z+w,b*z+h,back),centered(n,x,y,z,dye)]
def hint(n,y=-84.):return pad(n,mid(),yy(y))
def action(n):return centered(n,mid(),midy(153.))
def subtitle(n,alpha=None):
    # No plaques in the field of view. Keep a clean line in the lower matte.
    a0=1. if alpha is None else alpha
    return centered('Line'+n,mid(),yy(-40.),1.,color(1.,1.,1.,a0))
def label(n,x=51.,y=94.,z=1.,dye=Paper):return ink(n,x,addy(y,-data(n)[1]*z*.5),z,dye)
def stage(n):return [ink('StageBG',36.,28.),ink('Stage'+str(n),36.,28.)]
def branch(cases,fallback):
    q0=fallback
    for cond,a in reversed(cases):q0=iff(cond,a,q0)
    return q0
def rangeof(k,a,b):return both(ge(k,a),lt(k,b))
def timebar(t=None):
    return box(54.,119.,mul(334.,clamp(P('StageRatio')if t is None else t)),3.,Tide)
def count(k,total):
    digits=len(str(total))
    return [*number(fInt(k),315.-(digits-1)*26.*.55,79.,digits,.55,Tide),
            box(343.,87.,1.7,16.,Fog),*number(float(total),351.,79.,digits,.55)]
def wep():
    return pilotfn('ModuleReadout',
        ink('Module',-273.,-147.),
        iff(P('IsIon'),[ink('ModIon',-256.,-147.),label('Single',-99.,-127.)],[ink('ModLux',-256.,-147.),label('Auto',-99.,-127.)]),
        *number(fInt('ActiveCharge'),-257.,-105.,2,1.0),*number(fInt('Capacity'),-135.,-98.,2,.686,Fog),
        iff(P('IsIon'),box(-256.,-54.,mul(201.,P('CellRatio')),5.,Warn),box(-256.,-54.,mul(201.,P('CellRatio')),5.,Tide)),
        iff(either(P('Reloading'),P('Changing')),[
            iff(P('Reloading'),pad('Reload',mid(),midy(79.)),pad('Requip',mid(),midy(79.))),
            box(mid(-67.),midy(101.),134.,3.,BG),
            box(mid(-67.),midy(101.),mul(134.,clamp(choose(P('Reloading'),P('ExtractPhase'),P('EquipPhase')))),3.,Warn)
        ],iff(le(P('CellRatio'),.21),pad('LowCharge',xx(-154.),yy(-175.)))),
        iff(inv(either(P('Reloading'),P('Changing'))),iff(lt(P('DropAge'),.52),iff(ch(4),pad('FinishV',mid(),midy(54.),19.,5.),pad('Finish',mid(),midy(54.),19.,5.)),iff(lt(P('TearAge'),.342),pad('Shield',mid(),midy(54.),19.,5.),iff(lt(P('CutAgeFx'),.26),pad('Interrupt',mid(),midy(54.),19.,5.))))))
def suit():
    def m0(k):return label(k,222.,-57.)
    def health(k):return label(k,212.,-159.,.98)
    ground=branch([(P('IsAirborne'),m0('Jump')),(lt(P('LandingAge'),.177),m0('Land')),(P('GroundedLow'),m0('Low')),(P('Sprinting'),m0('Run')),(gt(P('PlanarSpeed'),6.),m0('Stride'))],m0('Rest'))
    vac=branch([(P('Recapture'),m0('Correct')),(P('FlightHold'),m0('Hold')),(P('Braking'),m0('Locked')),(P('Sprinting'),m0('Fast')),(inv(P('Coasting')),m0('Push')),(gt(P('DriftSpeed'),3.),m0('FreeMotion'))],m0('Hold'))
    return pilotfn('SuitReadout',bind('v0',choose(EVA,P('DriftSpeed'),P('PlanarSpeed'))),
        ink('Vitals',36.,-179.),
        iff(EVA,vac,ground),
        iff(le(HP,30.),[health('LowLife'),box(102.,-120.,mul(1.64,clamp(HP,0.,100.)),6.,Error)],
            [box(102.,-120.,mul(1.64,HP),6.,Tide),
             iff(P('Exhausted'),health('LowEnergy'),iff(both(lt(HP,99.9),gt(P('WoundAge'),P('RechargeDelay'))),health('Charging')))]),
        box(102.,-90.,mul(1.64,clamp(ST,0.,100.)),6.,Warn),
        *number(clamp(HP,0.,100.),277.,-130.,3,.494),*number(clamp(ST,0.,100.),277.,-100.,3,.494,Warn),
        *number(div('v0',100.),98.,-68.,2,.466),ink('Decimal',126.,-68.),*number(div('v0',10.),133.,-68.,1,.466))
def combat():
    step1=eq(P('BypassStep'),0)
    alternate=[label('Aisle'),*count('BypassStep',2),
        iff(PORT,iff(step1,action('AuthKey'),action('AuthKeyB')),iff(step1,hint('sidehint'),hint('side2')))]
    fight=[*count('OfflineCount',len(DOCK_CREW)),
        branch([(ge(P('FrontZone'),3),label('Terminal')),(eq(P('FrontZone'),2),label('Freight'))],label('Foyer')),
        branch([(lt(AT,4.7),hint('clear')),(lt(AT,10.2),hint('detour'))],iff(lt(AT,15.7),hint('cover')))]
    return pilotfn('BreachReadout',*stage(2),
        iff(ph(1),[
            iff(P('InSidePath'),alternate,fight),
            iff(both(lt(AT,9.8),lt(P('Zoom'),.5)),[
                ink('IFFKey',-323.,86.),centered('IFFGuard',-295.,107.),centered('IFFFriend',-173.,107.)])],
            iff(ph(2),[label('Auth'),*hint('elev')],[
                iff(P('SideRoute'),label('Shorted'),label('Cross')),
                iff(PORT,action('BoardKey'),hint('gate'))])),
        timebar())
def postcard():
    t=P('Postcard')
    # Choose the last successfully decoded photo. The captured pixels retain their
    # original aspect ratio on ultrawide or tall displays as well.
    return pilotfn('ViewPostcard',
        iff(sysop('IsValid',t),[
            bind('ratio',peak(.001,P('PlateRatio'))),
            bind('w0',least(1290.,mul(734.,'ratio'))),
            bind('h0',div('w0','ratio')),
            bind('left',mid(mul(-.5,'w0'))),bind('top',midy(mul(-.5,'h0'))),
            user('DrawRect',color(.001,.004,.008,.96),0.,0.,W,H),
            box(addx('left',-1.),addy('top',-1.),plus('w0',2.),plus('h0',2.),color(.16,.332,.41,.77)),
            user('DrawTexture',t,'left','top',sc('w0'),sc('h0'),0.,0.,1.,1.,Paper,q('BLEND_Opaque'),1.,False,0.),
            ink('PrintName','left',addy('top',-41.),.99,Fog),
            box('left',addy('top',-12.),49.,2.,Tide),
            centered('PrintClose',mid(),midy(416.),.92,Fog)]))
def shutter():
    corners=[]
    for x,sx0 in [(70.,1.),(-70.,-1.)]:
        for y,sy0 in [(72.,1.),(-143.,-1.)]:
            corners += [line(x,y,x+24.*sx0,y,Paper,1.22),line(x,y,x,y+24.*sy0,Paper,1.22)]
    return pilotfn('ThroughLens',
        *corners,iff(P('PhotoSteady'),hint('PrintHold',-89.),hint('PrintBlur',-89.)),
        box(mid(-128.),-62.,256.,3.9,Shade),box(mid(-128.),-62.,mul(256.,clamp(div(P('FrameHold'),.85))),3.9,Tide))
def intercept():
    rw=P('RaidWave');nda=P('ShieldLoss')
    charging=both(eq(rw,3),lt(nda,3))
    combat=branch([
        (eq(rw,0),[label('Stars'),*hint('gaze')]),
        (eq(rw,4),[label('Severed')]),
        (inv(P('ThreatActive')),label('Reinforce')),
        (eq(rw,1),[label('Raid1'),*count('DownThisWave',4)]),
        (eq(rw,2),[label('Raid2'),*count('DownThisWave',5)]),
        (charging,[label('Raid3'),*count('ShieldLoss',3)])],
        [label('Expose'),user('CapitalMeter')])
    return pilotfn('InterceptReadout',
        combat,
        iff(both(ge(rw,1),le(rw,3),inv(both(eq(rw,3),ge(nda,3)))),[
            ink('IFFWave',-261.,86.),
            *number(fInt('RaidWave'),-150.,95.,2,.665,Warn)]),
        branch([(both(charging,either(lt(P('ShieldAge'),2.13),lt(P('RaidAge'),7.39))),hint('shielded')),
            (both(eq(rw,1),lt(P('RaidAge'),6.7)),hint('hot'))],
            iff(both(eq(rw,3),ge(nda,3),lt(P('ShieldAge'),3.91)),hint('firecore'))))
def station():
    photo=iff(P('PhotoBusy'),hint('PrintWait'),iff(gt(P('PhotoNotice'),0.),
        branch([(eq(P('PhotoResult'),2),hint('PrintMade')),(eq(P('PhotoResult'),3),hint('PrintFault'))],hint('PrintCancel')),
        iff(P('NearHatch'),action('DockKey'),
           iff(lt(P('HandoffAge'),3.8),hint('pairup'),iff(P('PrintsHere'),hint('PrintAgain'),hint('outside'))))))
    rescue=iff(P('Rescued'),[label('Nozzle'),photo],[label('Crew'),iff(PORT,action('DirKey'),hint('pickup'))])
    s=[(ph(0),[label('Board'),*hint('gaze')]),
        (ph(1),[label('Reclaim'),*hint('look')]),
        (either(ph(2),ph(3)),[label('Cruise'),iff(P('NearHatch'),action('SealKey'),hint('look'))]),
        (ph(4),[label('Release'),*hint('crossline')]),(ph(5),[label('Vacate'),*hint('idle')]),
        (ph(6),[label('Outside'),*hint('gaze')]),
        (ph(7),iff(P('EvacClear'),rescue,user('InterceptReadout'))),
        (ph(8),[label('Air'),*hint('crossline')]),(ph(9),[label('Refill'),*hint('idle')]),(ph(10),label('Back'))]
    choice=[label('Aft'),iff(P('AtReturn'),action('DownKey'),iff(both(P('PrintsHere'),lt(AT,7.)),hint('PrintIdle'),hint('backtip')))]
    # Velocity decays exponentially under reverse thrust. Estimate for released inputs,
    # without anticipating future contacts, and round the clear distance to 0.1 m.
    estimate=[bind('brakeTo',plus(.05,div(peak(0.,minus(P('DriftSpeed'),2.3)),mul(100.,peak(.1,P('BrakeGain')))))),
        ink('Approach',36.,-225.),*number('brakeTo',245.,-217.,1,.45,Tide),
        ink('Decimal',262.,-217.),*number(mul('brakeTo',10.),270.,-217.,1,.45,Tide)]
    return pilotfn('StationReadout',*stage(4),branch(s,choice),timebar(),
        iff(both(ge(P('DriftSpeed'),40.),le(P('Wound'),.05),inv(P('FlightHold')),
                 inv(both(gt(P('BumpLevel'),.23),lt(P('ImpactAge'),.517)))),estimate),
        iff(both(ge(STEP,4),lt(STEP,11),inv(ph(7))),[
            ink('AirPanel',-273.,84.),
            *number(mul(P('ShellPressure'),101.3),-158.,92.,3,.55),
            box(-258.,132.,mul(207.,P('ShellPressure')),5.,Tide)]),
        iff(both(inv(P('InBriefing')),le(STEP,4),lt(P('OpTime'),9.)),pad('evatip',mid(),yy(-37.),22.,5.,.953)),
        iff(both(gt(P('BumpLevel'),.23),lt(P('ImpactAge'),.517)),pad('Rebound',xx(279.),yy(-206.))))
def heading():
    out=[bind('cm',g('GetPlayerCameraManager',0)),
         bind('(cr cp cy)',m('BreakRotator',call('PlayerCameraManager.GetCameraRotation','cm'))),
         bind('facing',choose(DRIVE,P('TruckHeading'),'cy')),
         bind('heading',choose(lt('facing',0.),plus(360.,'facing'),'facing')),
         ink('Heading',mid(-89.5),28.),*number('heading',mid(-57.),34.,3,.505)]
    out+=[branch([(lt('heading',22.5+j*45.),centered('Az'+str(j),mid(47.),47.)) for j in range(8)],centered('Az0',mid(47.),47.))]
    return pilotfn('Azimuth',*out)
def drift():
    return pilotfn('VelocityCue',
        bind('cm',g('GetPlayerCameraManager',0)),
        bind('turn',call('PlayerCameraManager.GetCameraRotation','cm')),
        bind('motion',normalize(P('Inertia'))),bind('side',dot('motion',right('turn'))),
        bind('vertical',dot('motion',up('turn'))),
        bind('span',mul(clamp(div(P('DriftSpeed'),620.)),143.)),
        bind('mx',plus(mid(),sc(mul('side','span')))),
        bind('my',minus(midy(),sc(mul('vertical','span')))),
        iff(both(gt(plus(ab('side'),ab('vertical')),.146),gt('span',17.)),[
            user('DrawLine',mid(),midy(),'mx','my',color(.274,.891,1.,.396),sc(1.3)),
            centered('Ring','mx','my')]))
def destination(alt=False):
    from field_hud import card
    p=P('AltGoal' if alt else'TargetSpot');shade=Warn if alt else Tide
    # HUD distance comes from the actor or the truck centre. The camera only supplies
    # the projection. Looking around, moving the boom or switching seats must not change it.
    actor=call('Actor.K2_GetActorLocation','pilot')
    eye=m('SelectVector',vector(P('TruckX'),P('TruckY'),P('TruckZ')),actor,DRIVE)
    base=[bind('cm',g('GetPlayerCameraManager',0)),
        bind('turn',call('PlayerCameraManager.GetCameraRotation','cm')),
        bind('eye',call('PlayerCameraManager.GetCameraLocation','cm')),
        bind('range',div(vsize(minus(p,eye)),100.))]
    def resolve(t,spot,side):
        high=230. if side else 195.
        return [
            bind(t+'toward',normalize(minus(spot,'eye'))),
            bind(t+'lat',dot(t+'toward',right('turn'))),bind(t+'vrt',dot(t+'toward',up('turn'))),
            bind(t+'ahead',dot(t+'toward',forward('turn'))),
            bind('('+t+'px '+t+'py '+t+'pz)',m('BreakVector',user('Project',spot,True))),
            bind(t+'infront',gt(t+'ahead',.027)),
            bind(t+'sx',choose(t+'infront',t+'px',choose(ge(t+'lat',0.),W,0.))),
            bind(t+'sy',choose(t+'infront',t+'py',minus(midy(),mul(t+'vrt',H)))),
            bind(t+'ix0',clamp(t+'sx',sc(87.),xx(-87.))),
            bind(t+'iy0',clamp(t+'sy',sc(high),yy(-308.))),
            bind(t+'quiet',both(lt(ab(minus(t+'ix0',mid())),sc(187.)),gt(t+'iy0',midy(-237. if side else -119.)),lt(t+'iy0',midy(226.)))),
            bind(t+'cy',choose(t+'quiet',midy(-220. if side else -118.),t+'iy0'))]
    base.extend(resolve('',p,alt))
    if alt:
        # When an optional and a primary waypoint share a screen edge, put the secondary
        # label one lane inwards, and only draw arrows when the *real* position is clipped.
        base.extend(resolve('main',P('TargetSpot'),False))
        base.extend([
            bind('paired',both(lt(ab(minus('mainix0','ix0')),sc(107.)),lt(ab(minus('maincy','cy')),sc(137.)))),
            bind('lane',choose(lt('mainix0',mid()),addx('mainix0',116.),addx('mainix0',-116.))),
            bind('ix',choose('paired','lane','ix0')),
            bind('origY',choose(both('paired',lt(ab(minus('ix',mid())),sc(187.)),gt('cy',midy(-220.)),lt('cy',midy(226.))),midy(-220.),'cy'))])
    else:base.extend([bind('ix','ix0'),bind('origY','cy')])
    # Our moving escort owns the friendly diamond. Move the navigation
    # label one full lane if the optional switch (or gate) would cover it.
    base += [
        bind('crowded',both(ch(2),gt(me('BuddyX'),0.),
            lt(ab(minus('ix',me('BuddyX'))),sc(124.)),lt(ab(minus('origY',me('BuddyY'))),sc(117.)))),
        bind('nextRow',choose(gt(me('BuddyY'),sc(322.)),addy(me('BuddyY'),-124.),addy(me('BuddyY'),126.))),
        bind('iy',choose('crowded',clamp('nextRow',sc(196.),yy(-162.)),'origY'))]
    return pilotfn('OptionalBeacon'if alt else 'PrimaryBeacon',*base,
        iff(both(gt('range',1.16),lt(P('Zoom'),.575)),[
            *([centered('PinAlt','ix','iy')] if alt else [
                iff(both(ch(4),ph(7),P('EvacClear'),inv(P('Rescued'))),[
                    centered('IFFFriend','ix','iy'),*pad('IFFName10','ix',addy('iy',-29.),12.,3.)],
                    centered('PinMain','ix','iy'))]),
            centered('Beacon','ix',addy('iy',29.)),
            *number(least(999.,'range'),addx('ix',-30.),addy('iy',17.),3,.457,shade),
            iff(gt('sx','ix0'),card('arrowr',addx('ix',15.),addy('iy',-11.))),
            iff(lt('sx','ix0'),card('arrowl',addx('ix',-36.),addy('iy',-11.))),
            iff(lt('sy','iy0'),card('arrowu',addx('ix',-11.),addy('iy',-69. if alt else -37.))),
            iff(gt('sy','iy0'),card('arrowd',addx('ix',-11.),addy('iy',45.))),
            *([iff(ch(2),pad('Way1','ix',addy('iy',-31.),13.,4.),iff(ch(1),pad('Way13','ix',addy('iy',-31.),13.,4.),pad('Way4','ix',addy('iy',-31.),13.,4.)))] if alt else [])
        ]))

def drivecluster():
    # The ring covers 0–80 km/h. A signed bar under the wind readout shows lateral drift.
    q=P('RoadSpeed')
    wheels0=[bind('tilt',mul(5.,m('DegSin',P('DriveSteer')))),
             bind('height0',mul(5.,m('DegCos',P('DriveSteer')))),
             bind('rear',choose(P('CrabMode'),'tilt',mul(-1.,'tilt')))]
    for x in (328.,344.):
        for y,turn in [(-138.,'tilt'),(-122.,'rear')]:
            wheels0.append(line(minus(xx(x),sc(turn)),addy(y,'height0'),addx(x,turn),minus(yy(y),sc('height0')),Paper,2.8))
    return pilotfn('TruckReadout',
        ink('Drive',36.,-208.),
        bind('speed',mul(ab(q),.036)),bind('cross',P('CrossWind')),
        bind('arc',plus(136.,mul(268.,clamp(div('speed',80.))))),
        bind('cs',m('DegCos','arc')),bind('sn',m('DegSin','arc')),
        line(addx(121.,mul('cs',48.)),addy(-120.,mul('sn',48.)),addx(121.,mul('cs',68.)),addy(-120.,mul('sn',68.)),Tide,4.),
        *number(least(99.,'speed'),86.,-158.,2,1.115),
        iff(gt(q,14.),centered('GearD',121.,-63.),iff(lt(q,-14.),centered('GearR',121.,-63.),centered('GearN',121.,-63.))),
        iff(eq(V,0),label('View0',222.,-182.),label('View1',222.,-182.)),
        iff(P('CrabMode'),ink('Crab',224.,-147.),ink('Steering',224.,-147.)),*wheels0,
        *number(ab('cross'),272.,-111.,2,.539),
        box(addx(289.,clamp(mul('cross',2.46),-64.,0.)), -66.,clamp(mul(ab('cross'),2.46),0.,64.),3.,Warn),
        box(addx(287.,clamp(mul('cross',2.46),-64.,64.)),-70.,4.,11.,Warn),
        iff(gt(P('BrakeLevel'),.31),label('Brake',302.,-182.),iff(P('Icy'),label('Ice',302.,-182.))),
        iff(ph(4),user('ParkAssist'),iff(both(ge(P('TruckX'),-1760.),le(P('TruckX'),7730.)),user('LockMargins'))))
def parking():
    # 07 has the same approach offsets and tolerances as TruckClearance in storyroad.
    def model(w):
        return user('DrawTexture',ref(SHEET0),addx('slotX',-19.),addy('slotY',-56.),
            sc(38.),sc(112.),*INK[w]['uv'],Paper,q('BLEND_Translucent'),1.,False,
            plus(90.,clamp(P('TruckHeading'),-17.,17.)),m('MakeVector2D',.5,.5))
    def status(k):return label('Slot'+k,-150.,-188.)
    return pilotfn('ParkAssist',
        bind('dX',minus(P('TruckX'),10875.)),bind('dY',minus(P('TruckY'),660.)),
        bind('slotX',addx(-197.,clamp(mul('dX',.05),-82.,82.))),
        bind('slotY',addy(-106.,clamp(mul('dY',.084),-23.,23.))),
        ink('Parking',-358.,-209.),
        iff(P('CanPark'),model('TruckGood'),model('TruckBad')),
        branch([(P('CanPark'),status('Ready')),(le('dX',-472.),status('Ahead')),
            (ge('dX',472.),status('Back')),(ge(ab(P('TruckHeading')),5.7),status('Align')),
            (le('dY',-125.),status('Right')),(ge('dY',125.),status('Left'))],status('Halt')))
def margins():
    read=[]
    for k,cx in [('ClearLeft',-308.),('ClearRight',-86.)]:
        v0=P(k)
        read.extend([bind('abs'+k,least(999.,ab(v0))),
            iff(lt(v0,0.),[box(addx(cx,-32.),-107.,7.,2.6,Error),*number('abs'+k,addx(cx,-22.),-119.,3,.508,Error)],number('abs'+k,addx(cx,-22.),-119.,3,.508,Tide))])
    return pilotfn('LockMargins',
        ink('Door',-358.,-209.),
        *read,
        bind('shift',clamp(mul(.208,minus(P('ClearLeft'),P('ClearRight'))),-43.,43.)),
        bind('pos',addx(-197.,'shift')),
        iff(P('PortalBad'),centered('TruckBad','pos',-111.),centered('TruckGood','pos',-111.)),
        box(addx('pos',-2.5),-65.,5.,14.,Paper),
        branch([(lt(P('DoorRatio'),.8),label('Shut',-157.,-188.)),
            (both(lt(P('ClearLeft'),0.),lt(P('ClearRight'),0.)),label('StopGate',-157.,-188.)),
            (lt(P('ClearLeft'),0.),label('RightGate',-157.,-188.)),
            (lt(P('ClearRight'),0.),label('LeftGate',-157.,-188.)),
            (gt(P('TruckX'),6370.),label('HoldGate',-157.,-188.))],label('Sure',-157.,-188.)))
def can_resume():
    return both(ch(1),P('HasSave'),rangeof(P('SavedVisit'),2,8),inv(P('FreezePose')),inv(P('JumpQueued')))
def visit_card(x,y,dye=Paper):
    return branch([(eq(P('SavedVisit'),j),ink('Save'+str(j),x,y,1.,dye))for j in range(2,7)],ink('Save7',x,y,1.,dye))
def driver():
    prompt=branch([
        (PORT,iff(P('CanPark'),action('ExitKey'),action('InspectKey'))),
        (both(lt(P('BumpAge'),1.75),P('PortalBad'),ge(P('TruckX'),3910.)),hint('gatewarn')),
        (either(P('OffShoulder'),lt(P('BumpAge'),1.26)),hint('LostRoad')),
        (P('AtBay'),hint('warnstop')),
        (ph(0),iff(both(lt(P('OpTime'),27.),lt(P('TruckX'),-65900.)),hint('drivetip'),hint('choice'))),
        (ph(1),iff(eq(P('SavedBranch'),2),
            iff(rangeof(P('TruckX'),-46100.,-41225.),hint('waitbay'),
                iff(lt(P('MountAge'),3.55),hint('goRun'),iff(lt(AT,5.9),hint('bend')))),
            iff(either(lt(AT,6.74),both(P('Icy'),lt(P('BrakeLevel'),.11))),hint('sidewind')))),
        (ph(2),iff(gt(P('TruckX'),-2000.),hint('aimGate'))),(ph(3),hint('through'))
    ],hint('park'))
    chapter=branch([(ph(0),label('Fork')),(ph(1),iff(eq(P('SavedBranch'),2),label('Trough'),label('Ridge'))),
        (ph(2),label('Align')),(ph(3),label('Through'))],label('Park'))
    return pilotfn('RoadReadout',*stage(1),timebar(),
        iff(DRIVE,[
            chapter,user('TruckReadout'),prompt,
            iff(both(can_resume(),ph(0),lt(ab(P('RoadSpeed')),57.)),visit_card(-373.,76.)),
            iff(both(inv(PORT),inv(ph(3)),inv(ph(4)),gt(P('ObjectiveRange'),2077.)),user('PrimaryBeacon')),
            iff(lt(P('BumpAge'),1.56),pad('rescuer',mid(),yy(-37.),22.,5.,.947))
        ],[
            iff(ph(5),[label('Inside'),iff(P('NearTruck'),action('DriveKey'),iff(PORT,action('ForwardKey'),hint('walkbase')))],
                [label('Bay'),iff(P('NearTruck'),action('DriveKey'),hint('watchbay'))]),
            user('SuitReadout'),
            iff(inv(both(PORT,inv(P('NearTruck')))),user('PrimaryBeacon')),
            iff(both(ph(5),inv(P('NearTruck')),inv(PORT)),user('OptionalBeacon'))
        ]))
def lift():
    moving=[ink('Ride',36.,-121.),
        iff(lt(P('TransitTime'),1.27),label('Tied',221.,-101.),iff(ph(2),label('Halted',221.,-101.),iff(ch(3),label('Lift',221.,-101.),label('Lower',221.,-101.)))),
        box(104.,-58.,mul(111.,P('RideRatio')),4.,Tide),
        *number(mul(P('RideRatio'),100.),224.,-70.,3,.483),
        iff(both(ph(1),rangeof(P('TransitTime'),1.38,5.93)),hint('roam')),
        iff(ph(2),iff(PORT,action('StandKey'),hint('Unlock')))]
    walk=[
        iff(ch(3),stage(3),stage(5)),timebar(),
        iff(ph(0),[label('GetSeat'),iff(PORT,action('SitKey'),hint('seat'))],
            [iff(ch(3),label('Boarding'),label('GetBack')),iff(PORT,iff(ch(3),action('OrbitKey'),action('BayKey')),hint('walkout'))]),
        iff(inv(PORT),user('PrimaryBeacon')),user('SuitReadout')]
    return pilotfn('CabinReadout',iff(SIT,moving,walk))
def garage():
    return pilotfn('GarageReadout',*stage(6),timebar(),
        iff(ph(0),[label('HomeBay'),*hint('checklot')],[label('Inspect'),iff(PORT,action('CoreKey'),hint('coretip'))]),
        iff(inv(PORT),user('PrimaryBeacon')),user('SuitReadout'))
def course():
    g=[ink('StarMap',36.,98.),
       iff(ph(3),label('PlotA',58.,184.),iff(ph(4),label('PlotB',58.,184.),label('PlotC',58.,184.)))]
    for i in [1,2,3]:
        key='Course'+str(i);row=133.+i*86.
        g.append(iff(eq(P('CourseSelect'),i),[ink(key+'On',59.,row),ink('Arc'+str(i),60.,538.)],ink(key+'Off',59.,row)))
    g.extend([
        iff(ph(3),hint('picktip',-71.),[
            ink('Bearing',mid(-409.),-250.),
            centered('Tolerance',mid(mul(384.,clamp(P('CourseAim'),-1.,1.))),-188.),
            centered('Needle',mid(mul(384.,clamp(P('CourseActual'),-1.,1.))),-193.),
            box(mid(-384.),-133.,mul(768.,clamp(P('CourseStable'))),4.,Tide),
            *number(mul(100.,clamp(P('CourseStable'))),mid(316.),-238.,3,.50,Tide),
            iff(ph(5),[label('Complete',mid(-160.),-226.),*hint('donetip',-71.)],
                iff(ge(P('CourseStable'),.999),[label('Settle',mid(-160.),-226.),centered('LockKey',mid(),-71.)],
                   [iff(le(ab(minus(P('CourseActual'),P('CourseAim'))),.078),label('Drift',mid(-160.),-226.),label('Aim',mid(-160.),-226.)),*hint('trimtip',-71.)]))
        ])])
    return pilotfn('TrackEarth',*g)
def closeout():
    return pilotfn('EndJourney',
        user('DrawRect',color(.003,.012,.018,.216),0.,0.,W,H),
        centered('JourneyEnd',mid(),midy(139.)),
        iff(eq(P('SavedBranch'),1),label('LastRidge',mid(-302.),midy(154.)),iff(eq(P('SavedBranch'),2),label('LastTrough',mid(-302.),midy(154.)),label('LastOther',mid(-302.),midy(154.)))),
        iff(P('IsPassenger'),label('LastPassenger',mid(-87.),midy(154.)),label('LastOther',mid(-87.),midy(154.))))
def core():
    links=branch([(P('ChartWithin'),action('SkyKey')),(P('ExitWithin'),action('EndKey')),(P('GarageWithin'),action('BackKey'))],hint('freewalk'))
    walking=[*stage(7),timebar(),
        iff(ph(0),[label('LiftOff'),iff(PORT,action('LeverKey'),hint('thrust'))],iff(ph(1),label('Burning'),[label('Walk'),links])),
        iff(both(inv(PORT),inv(ph(1)),inv(P('ChartWithin')),inv(P('ExitWithin')),inv(P('GarageWithin'))),user('PrimaryBeacon')),
        user('SuitReadout')]
    return pilotfn('EngineReadout',iff(ph(6),user('EndJourney'),iff(rangeof(STEP,3,6),user('TrackEarth'),walking)))

def survey(j,objective=None,extra_target=None):
    s=GUIDE['Plan'+str(j)];w,h=s['wh']
    ox,oy=s['origin'];dx,dy=s['pixel']
    rect=s.get('inner',[59.,88.,905.,399.])
    actual=call('Actor.K2_GetActorLocation','pilot')
    if j in (1,6,8,9):actual=m('SelectVector',vector(P('TruckX'),P('TruckY'),P('TruckZ')),actual,DRIVE)
    elements=[user('DrawTexture',ref(GFILE),mid(-w*.5),midy(-h*.5),sc(w),sc(h),*s['uv'],Paper,q('BLEND_Translucent'),1.,False,0.),
        bind('cm',g('GetPlayerCameraManager',0)),bind('(cr cp cy)',m('BreakRotator',call('PlayerCameraManager.GetCameraRotation','cm')))]
    for k,pt in [('tip',objective if objective is not None else P('TargetSpot')),('us',actual)]:
        x=k+'x';y=k+'y'
        elements.extend([bind('('+k+'xx '+k+'yy '+k+'zz)',m('BreakVector',pt)),
            bind(x,addx(mid(),clamp(plus(ox-w*.5,mul(k+'xx',dx)),rect[0]-w*.5,rect[2]-w*.5))),
            bind(y,addy(midy(),clamp(plus(oy-h*.5,mul(k+'yy',dy)),rect[1]-h*.5,rect[3]-h*.5)))])
    tip=centered('PinAlt','tipx','tipy',1.33)
    if j in (2,10):
        from sector import RAIDER,FOE,isvalid,actorpos
        from rv_marks import dispatch
        def loc(k,point,icon,size):
            return [bind('('+k+'A '+k+'B '+k+'C)',m('BreakVector',point)),
                bind(k+'Mu',addx(mid(),clamp(plus(ox-w*.5,mul(k+'A',dx)),rect[0]-w*.5,rect[2]-w*.5))),
                bind(k+'Nu',addy(midy(),clamp(plus(oy-h*.5,mul(k+'B',dy)),rect[1]-h*.5,rect[3]-h*.5))),
                centered(icon,k+'Mu',k+'Nu',size)]
        actors=[]
        if j==2:
            actors.extend(loc('companion',dispatch('GuideSpot'),'IFFFriend',1.14))
        # Project the same live contacts as the sight, without exposing an
        # unopened room, stale target slots or the actors of a later wave.
        cls=RAIDER if j==10 else FOE
        for n in range(1,8 if j==10 else len(DOCK_CREW)+1):
            gl='glow'+str(n);fig=gl+'agent'
            q0=dispatch(('Contact' if j==10 else 'DockGuard')+str(n))
            valid=[inv(call(cls+'.Dormant',fig)),call(cls+'.MarkVisible',fig)]
            if j==10:valid.append(call(cls+'.Targetable',fig))
            actors.extend([bind(gl+'body',q0),iff(isvalid(gl+'body'),[
                bind(fig,cast(cls,gl+'body')),
                iff(both(*valid),loc(gl,actorpos(fig),'IFFHull'if j==10 else 'IFFGuard',.77))])])
        elements.append(iff(isvalid(P('RouteNode')),actors))
        if j==10:
            visible=either(inv(ph(7)),P('EvacClear'))
            if extra_target is not None:visible=either(visible,extra_target)
            elements.append(iff(visible,tip))
            # Targetable contacts disappear with the relay. No static ship or rescue icon underneath.
        else:elements.append(iff(either(P('InSidePath'),ge(STEP,2)),tip))
    else:elements.append(tip)
    elements.extend([bind('facing',choose(DRIVE,P('TruckHeading'),'cy')),
        bind('facex',mul(dx,m('DegCos','facing'))),bind('facey',mul(dy,m('DegSin','facing'))),
        bind('angle',m('DegAtan2','facey','facex'))])
    # A single rotating sprite replaces eight lines. Positive UV Y points to the right of north.
    a=INK['Direction']
    elements.append(user('DrawTexture',ref(SHEET0),addx('usx',-21.),addy('usy',-21.),sc(42.),sc(42.),
        *a['uv'],Paper,q('BLEND_Translucent'),1.,False,'angle',m('MakeVector2D',.5,.5)))
    return pilotfn('Map'+str(j),*elements)
def overlay_map():
    links=[]
    if 'Plan10' in GUIDE:links.append((both(ch(4),ge(STEP,6),le(STEP,8)),user('Map10')))
    if 'Plan9' in GUIDE:links.append((both(ch(1),ph(6)),user('Map9')))
    if 'Plan8' in GUIDE:links.append((both(ch(1),ge(P('TruckX'),-611.)),user('Map8')))
    links.extend((ch(int(k[4:])),user('Map'+k[4:]))for k in GUIDE if int(k[4:])<=7)
    return pilotfn('RouteChart',user('DrawRect',color(.003,.011,.019,.564),0.,0.,W,H),branch(links,user('Map2')))
# Local seconds in the five authored films. Do not derive offsets from the edited reel.
DIALOGUE=read(B/'SoundLab/Dialogue.json')
CUE_WINDOWS=[(row['reel'],*row['sync'],k)for k,row in DIALOGUE.items()if row['sync']]
RADIO_ORDER=tuple(k for k,v in sorted(DIALOGUE.items(),key=lambda z:z[1]['voice_code']) if v['voice_code'])
SCENE_IDS=[(11,9.17,13.92),(21,.23,3.41),(31,.25,3.74),(71,.29,4.09),(72,.42,4.19)]
def fades(age,a,b,into=.097,out=.118):
    return clamp(least(div(minus(age,a),into),div(minus(b,age),out)))
def aircalls():
    import response_hud
    from story import ramp
    # The player's VO timer owns interruptions and pauses. No independent HUD clock.
    code=P('VoiceCode');age=P('VoiceAge');end=P('VoiceLength')
    calls=[(eq(code,i),centered('VO'+key,mid(),'captionY',1.,'captionTint'))for i,key in enumerate(RADIO_ORDER,1)]
    calls.insert(0,(eq(code,32),response_hud.caption()))
    import landing_hud
    calls.insert(0,(eq(code,33),landing_hud.tag('VOFrontReady',mid(),'captionY',1.,'captionTint')))
    calls.insert(0,(eq(code,34),centered('VOWaveTwo',mid(),'captionY',1.,'captionTint')))
    calls.insert(0,(eq(code,35),landing_hud.tag('VOHaulIn',mid(),'captionY',1.,'captionTint')))
    calls.insert(0,(eq(code,36),landing_hud.tag('VOHaulDone',mid(),'captionY',1.,'captionTint')))
    # Both edits of this recorded line share the same once-only cue.
    calls.insert(0,(both(eq(code,DIALOGUE['LockAlert']['voice_code']),lt(end,1.31)),centered('VOLockNear',mid(),'captionY',1.,'captionTint')))
    return pilotfn('RadioReadout',
        iff(both(rangeof(age,0.,end),inv(both(ch(7),ph(6)))),[
            bind('rise',mul(ramp(P('BastionAge'),.095,.685),minus(1.,ramp(P('BastionExit'),.055,.501)))),
            bind('captionY',choose(both(ch(7),ge(STEP,3)),midy(-199.),choose(both(DRIVE,eq(V,0)),midy(143.),
                choose(P('OnBastion'),mix(yy(-84.),midy(194.),'rise'),
                    choose(both(either(ch(2),ch(4)),inv(P('QuietZone')),inv(P('CleanView'))),yy(-122.),yy(-84.)))))),
            bind('captionTint',color(1.,1.,1.,fades(age,0.,end))),
            branch(calls[:-1],iff(*calls[-1]))]))
def afterlight():
    import storyfilm
    matte=color(0.,0.,0.,1.)
    return pilotfn('AfterlightReadout',
        user('DrawRect',matte,0.,0.,W,H),
        bind('filmWidth',least(W,mul(H,1920./816.))),
        bind('filmHeight',mul('filmWidth',816./1920.)),
        bind('filmX',mul(.5,minus(W,'filmWidth'))),bind('filmY',mul(.5,minus(H,'filmHeight'))),
        iff(P('AfterlightRunning'),user('DrawTexture',ref(storyfilm.FRAME),'filmX','filmY','filmWidth','filmHeight',
            0.,0.,1.,1.,Paper,q('BLEND_Opaque'),1.,False,0.)),
        iff(P('FreezePose'),pad('LockCam',mid(),yy(38.))))
def movie():
    from response_hud import symbol
    matte=color(.0,.0,.0,1.)
    windows=[iff(both(ci(22),rangeof(CLK,.321,2.064)),
        centered('VOLift',mid(),yy(-135.),1.,color(1.,1.,1.,fades(CLK,.321,2.064)))),
        iff(both(ci(22),rangeof(CLK,4.386,7.647)),
            symbol('Lift',mid(),yy(-135.),1.,color(1.,1.,1.,fades(CLK,4.386,7.647,.251,.25))))]
    for code,a,b,k in CUE_WINDOWS:
        if k=='Unload':
            a,b=.328,2.089
            import landing_hud
            windows.append(iff(both(ci(code),rangeof(CLK,a,b)),
                landing_hud.tag('PowerLine',mid(),yy(-40.),1.,color(1.,1.,1.,fades(CLK,a,b)))))
        else:
            windows.append(iff(both(ci(code),rangeof(CLK,a,b)),subtitle(k,fades(CLK,a,b))))
    return pilotfn('ReelReadout',
        user('DrawRect',matte,0.,0.,W,sc(77.)),user('DrawRect',matte,0.,yy(-77.),W,sc(77.)),
        # L / F10 can queue the next level without resetting CutAge. Drop every
        # overlay on the transfer frame while retaining the letterbox through the fade.
        iff(inv(P('JumpQueued')),[
            iff(P('FreezePose'),pad('LockCam',mid(),yy(38.))),
            *windows,
            iff(both(ci(72),rangeof(CLK,9.9,15.4)),centered('Title',mid(),midy(),1.,
                color(1.,1.,1.,fades(CLK,9.9,15.4,.55,.55))))]))
def offline():
    return pilotfn('RecoverReadout',
        user('DrawRect',color(.004,.019,.027,.512),0.,0.,W,H),
        centered('Off',mid(),midy()),
        *number(least(P('OpTime'),999.),mid(-261.),midy(3.),3,.872),
        *number(least(fInt('TotalHits'),999.),mid(-79.),midy(3.),3,.872,Tide),
        *number(fInt('OfflineCount'),mid(104.),midy(3.),2,.872))
def manual():
    def layer(k):
        if k in HANDBOOK:return page(k,mid(-450.),midy(-224.))
        return ink('Book'+k,mid(-450.),midy(-224.))
    return pilotfn('JourneyManual',
        user('DrawRect',color(.003,.011,.019,.558),0.,0.,W,H),
        page('Manual',mid(-483.),midy(-320.)),
        iff(P('AllowDisplay'),branch([(eq(P('PictureMode'),i),ink('Quality'+str(i),mid(-79.),midy(-301.)))for i in (1,2)],ink('Quality0',mid(-79.),midy(-301.)))),
        iff(can_resume(),ink('ManualVisit',mid(32.),midy(79.5)),ink('AutoItinerary',mid(32.),midy(79.5))),
        branch([(CUT,layer('Film')),(DRIVE,layer('Drive')),(ch(2),layer('Combat')),
            (ch(3),layer('Cabin')),(ch(5),layer('Berth')),
            (both(ch(4),P('OnBastion')),layer('Console')),(both(ch(4),inv(ph(7))),layer('Dock')),
            (ch(4),layer('Orbit')),(both(ch(7),rangeof(STEP,3,6)),layer('Trim')),(ch(7),layer('Core'))],layer('Walk')))
def doubledeck():
    # All projections and hit ticks are gated by gameplay, never drawn over a cinematic.
    return pilotfn('CrewReadout',
        user('Affiliations'),
        iff(ch(2),user('BreachReadout'),user('StationReadout')),
        user('SuitReadout'),iff(inv(P('QuietZone')),[user('ModuleReadout'),user('SightMarks')]),user('Knock'),
        iff(both(EVA,gt(P('DriftSpeed'),24.),inv(P('OrbitActive'))),user('VelocityCue')),
        iff(either(
            both(ch(2),inv(PORT),either(both(ph(1),P('InSidePath')),ph(3))),
            both(ch(4),inv(PORT),inv(either(ph(5),ph(9))),either(inv(ph(7)),P('EvacClear')))),user('PrimaryBeacon')),
        iff(both(ch(2),ph(1),inv(P('InSidePath')),lt(P('Zoom'),.15)),user('OptionalBeacon')))
def guide():
    visible=inv(both(ch(7),ge(STEP,3)))
    normal=[
        iff(visible,[
            iff(SIT,iff(both(ph(2),PORT),ink('ExitBar',-373.,28.),iff(both(ph(1),gt(P('TransitTime'),1.35)),ink('SeatBar',-373.,28.),ink('TieBar',-373.,28.))), [iff(DRIVE,ink('DriveBar',-373.,28.),ink('KeyBar',-373.,28.)),user('Azimuth')])]),
        branch([(ch(1),user('RoadReadout')),(either(ch(2),ch(4)),user('CrewReadout')),(either(ch(3),ch(5)),user('CabinReadout')),(ch(6),user('GarageReadout'))],user('EngineReadout')),
        iff(P('FreezePose'),pad('LockCam',mid(),yy(111.)),iff(P('IsSlow'),pad('SlowMotion',mid(),yy(111.)))),
        branch([(gt(P('EntryWarning'),0.),pad('NoLift',mid(),yy(167.))),
                (P('ArrivalNeedsSave'),pad('StationRetry',mid(),yy(167.))),
                (P('LogFailed'),pad('LogError',mid(),yy(167.)))],
            iff(both(P('LogOK'),lt(minus(P('OpTime'),P('LastSave')),2.1)),pad('CheckpointOK',mid(),yy(167.))))]
    return pilotfn('JourneyReadout',
        iff(P('InBriefing'),user('JourneyManual'),
            iff(P('Downed'),user('RecoverReadout'),
                iff(CUT,user('ReelReadout'),
                    [iff(both(pressed('Tab'),visible,inv(SIT)),user('RouteChart'),iff(P('OnBastion'),user('Emplacement'),normal)),
                     iff(gt(P('VoiceCode'),0),user('RadioReadout'))]))))
def rig_visible():
    # Keep debugging views out of cinematics, pause screens and the navigation chart.
    return inv(both(P('InStory'),either(CUT,P('Downed'),P('InBriefing'),P('CleanView'),
        both(ch(7),ge(STEP,3)),both(pressed('Tab'),inv(SIT)))))
def stationcard():
    # The location card bridges travel at a sealed door. No fictitious progress
    # or time estimate. Use one short caption and the same 7 route stops in both directions.
    def title(i):
        return [ink('Arrive'+str(i),117.,-141.,1.,'paperKey'),ink('Place'+str(i),118.,-101.,1.,'paperKey')]
    marks=[]
    for j in range(7):
        marks.append(iff(eq('target',j+1),box(221.+j*24.,-91.,19.,3.,'lit'),box(221.+j*24.,-91.,19.,2.,'rail')))
    return pilotfn('GateCard',
        bind('fade',clamp(div(minus(P('Fading'),.53),.45))),
        bind('target',m('SelectInt',P('Passage'),C,P('JumpQueued'))),
        bind('lit',color(.219,.937,.799,'fade')),
        bind('rail',color(.102,.227,.273,'fade')),
        bind('paperKey',color(.99,.995,1.,'fade')),
        box(99.,-137.,2.,58.,'lit'),
        branch([(eq('target',i),title(i))for i in range(1,7)],title(7)),*marks)
def transitions():
    return iff(both(P('InStory'),gt(P('Fading'),.002),inv(P('InBriefing'))),
        user('DrawRect',color(.0,.0,.0,P('Fading')),0.,0.,W,H))
def interface():
    import rv_marks
    import bs_hud
    return [*rv_marks.funcs(),*bs_hud.funcs(),intercept(),guide(),doubledeck(),postcard(),shutter(),manual(),movie(),afterlight(),stationcard(),aircalls(),offline(),suit(),wep(),combat(),station(),
            drivecluster(),margins(),parking(),driver(),lift(),garage(),course(),closeout(),core(),
            destination(False),destination(True),drift(),heading(),overlay_map(),*[survey(int(k[4:]))for k in GUIDE]]

