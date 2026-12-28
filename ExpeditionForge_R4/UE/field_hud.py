"""Projected beacons, signed drift, state-aware controls, damage readout, and review overlay."""
from ps_hud import *
from sector import dot,forward,right,up,normalize
CARDS=read(D/'field.json');SHEET=GAME+'/T_PS_Expedition'
Red=color(1.,.114,.055,1.)
A=pilot('InSpace');HP=pilot('Life');ST=pilot('Energy');STEP=pilot('Checkpoint')
def card(k,x,y,sz=1.,shade=None):
    e=CARDS[k];w,h=e['wh']
    return user('DrawTexture',ref(SHEET),xx(x),yy(y),sc(w*sz),sc(h*sz),*e['uv'],shade or color(1.,1.,1.,1.),q('BLEND_Translucent'),1.,False,0.)
def debrief():
    return pilotfn('Debrief',
        user('DrawRect',color(.003,.009,.016,.394),0.,0.,W,H),
        iff(pilot('Downed'),card('down',mid(-280.),midy(-157.)),iff(A,card('home',mid(-280.),midy(-157.)),card('sent',mid(-280.),midy(-157.)))),
        *number(least(999.,pilot('OpTime')),mid(-255.),midy(32.),3,.62,Blue),
        *number(least(999.,fInt('TotalHits')),mid(-125.),midy(32.),3,.62),
        *number(fInt('OfflineCount'),mid(5.),midy(32.),2,.62),
        *number(HP,mid(135.),midy(32.),3,.62))
def health():
    def state(v):return draw(v,260.,-144.)
    def kind(v):return card(v,203.,-145.)
    ground=iff(pilot('IsAirborne'),state('jump'),
        iff(lt(pilot('LandingAge'),.21),state('land'),
        iff(pilot('GroundedLow'),state('crouch'),
        iff(gt(pilot('PlanarSpeed'),230.),state('run'),
        iff(gt(pilot('PlanarSpeed'),8.),state('walk'),state('still'))))))
    vacuum=iff(pilot('Recapture'),kind('upright'),
        iff(pilot('Braking'),kind('brake'),
        iff(pilot('Sprinting'),kind('burst'),
        iff(pilot('Coasting'),iff(gt(pilot('DriftSpeed'),5.),kind('coast'),kind('stillFly')),kind('up')))))
    return pilotfn('Health',
        card('health',39.,-151.),
        iff(pilot('Exhausted'),kind('stuck'),iff(A,vacuum,ground)),
        *number(HP,244.,-108.,3,.49),*number(ST,244.,-78.,3,.49,Amber),
        iff(gt(HP,0.),iff(gt(HP,29.),box(101.,-97.5,mul(1.38,HP),7.,Blue),box(101.,-97.5,mul(1.38,HP),7.,Red))),
        box(101.,-67.5,mul(1.38,ST),7.,Amber),
        card('reviewKeys',39.,-202.),
        *number(div(pilot('PlanarSpeed'),100.),142.,-144.,1,.48),card('periodPoint',156.,-142.),
        *number(div(pilot('PlanarSpeed'),10.),161.,-144.,1,.48),card('vitalUnit',181.,-143.))

def navigation():
    point=pilot('TargetSpot')
    # For objects outside the viewport, use the camera basis to choose a stable edge.
    rhs=right('turn');u0=up('turn')
    return pilotfn('Beacon',
        bind('cam',g('GetPlayerCameraManager',0)),
        bind('turn',call('PlayerCameraManager.GetCameraRotation','cam')),
        bind('toward',normalize(minus(point,call('PlayerCameraManager.GetCameraLocation','cam')))),
        bind('lat',dot('toward',rhs)),bind('vrt',dot('toward',u0)),bind('ahead',dot('toward',forward('turn'))),
        bind('(px py pz)',m('BreakVector',user('Project',point,True))),
        bind('sx',choose(gt('ahead',.02),'px',choose(ge('lat',0.),W,0.))),
        bind('sy',choose(gt('ahead',.02),'py',minus(midy(),mul('vrt',H)))),
        bind('ix',clamp('sx',sc(61.),xx(-61.))),bind('iy',clamp('sy',sc(168.),yy(-261.))),
        bind('ax',minus('ix',sc(42.))),bind('ay',minus('iy',sc(16.))),
        iff(gt(pilot('ObjectiveRange'),choose(A,75.,362.)),[
            card('flyPoint','ax','ay'),
            *number(least(99.,div(pilot('ObjectiveRange'),100.)),minus('ix',sc(18.)),plus('iy',sc(21.)),2,.452),
            iff(gt('sx','ix'),card('arrowr',plus('ix',sc(21.)),minus('iy',sc(11.)))),
            iff(lt('sx','ix'),card('arrowl',minus('ix',sc(43.)),minus('iy',sc(11.)))),
            iff(lt('sy','iy'),card('arrowu',minus('ix',sc(11.)),minus('iy',sc(40.)))),
            iff(gt('sy','iy'),card('arrowd',minus('ix',sc(11.)),plus('iy',sc(50.))))
        ]),
        iff(both(A,gt(pilot('DriftSpeed'),24.),inv(pilot('OrbitActive'))),[
            bind('motion',normalize(pilot('Inertia'))),
            bind('side',dot('motion',rhs)),bind('vertical',dot('motion',u0)),
            bind('span',mul(clamp(div(pilot('DriftSpeed'),680.)),144.)),
            bind('mx',plus(mid(),sc(mul('side','span')))),
            bind('my',minus(midy(),sc(mul('vertical','span')))),
            iff(gt(plus(ab('side'),ab('vertical')),.18),[
                user('DrawLine',mid(),midy(),'mx','my',color(.274,.891,1.,.326),sc(1.1)),
                *[user('DrawLine',plus('mx',sc(5.*math.cos(t*.785398))),plus('my',sc(5.*math.sin(t*.785398))),
                       plus('mx',sc(5.*math.cos((t+1)*.785398))),plus('my',sc(5.*math.sin((t+1)*.785398))),Blue,sc(1.53))for t in range(8)]
            ])
        ]))
def instruction():
    def say(k):return card('say'+k,mid(-205.),-113.)
    ground=iff(pilot('OutsideRing'),iff(pilot('Traversing'),say('wait'),say('approach')),
        iff(eq(STEP,0),say('start'),
        iff(pilot('InFront'),say('block'),
        iff(eq(STEP,1),say('keep'),
        iff(eq(STEP,2),say('fix'),iff(eq(STEP,3),say('move'),say('final')))))))
    orb=iff(pilot('InReach'),iff(pilot('TooQuick'),say('fast'),say('connect')),
        iff(lt(pilot('StatusAge'),1.58),say('clear'),
        iff(lt(pilot('OpAge'),8.8),say('dive'),card('vacKeys',mid(-175.),-106.))))
    return pilotfn('Cue',
        iff(pilot('HoldingLink'),say('working'),iff(A,iff(pilot('OutsideRing'),say('edge'),orb),ground)),
        iff(gt(pilot('Interact'),0.),[
            box(mid(-202.),-66.,404.,4.9,BG),box(mid(-202.),-66.,mul(404.,pilot('Interact')),4.9,Blue)
        ]))
def readout():
    def stage(k):return card(k,171.,66.)
    a=iff(A,[
        card('flight',39.,31.),
        iff(eq(STEP,0),stage('cell1'),iff(eq(STEP,1),stage('cell2'),stage('cell3'))),
        box(57.,119.,mul(322.,pilot('StageRatio')),4.,Blue),
        *(box(57+i*322./3.,117.,2.6,9.,BG) for i in (1,2))
    ],[
        card('base',39.,31.),
        iff(eq(STEP,0),stage('prep'),iff(eq(STEP,1),stage('follow'),iff(eq(STEP,2),stage('link'),iff(eq(STEP,3),stage('haul'),stage('handover'))))),
        box(57.,119.,mul(322.,pilot('RailRatio')),4.,Amber),box(213.,117.,3.,9.,BG)
    ])
    return pilotfn('Task',a,
        card('selectMap',-643.,31.),card('stats',-261.,86.),
        *number(fInt('OfflineCount'),-203.,93.,2,.52,Blue),*number(least(999.,pilot('OpTime')),-102.,93.,3,.52),
        iff(pilot('IsSlow'),draw('slow',39.,148.)),
        iff(pilot('DrawRig'),draw('skeleton',39.,191.)),
        iff(pilot('FreezePose'),draw('frozen',mid(-153.),50.)))
def damage():
    import response_hud
    return pilotfn('Knock',
        *response_hud.shield(),
        iff(gt(pilot('BumpLevel'),.27),[
            iff(pilot('InStory'),[
                box(36.,-185.,312.,3.,BG),
                box(36.,-185.,mul(312.,pilot('BumpLevel')),3.,Amber)],
                [box(mid(-95.),midy(83.),190.,3.,BG),
                box(mid(-95.),midy(83.),mul(190.,pilot('BumpLevel')),3.,Amber)])]))
def paint():
    modes=iff(pilot('InField'),[
        iff(either(pilot('Downed'),pilot('Delivered')),user('Debrief'),[
            user('Task'),user('Beacon'),user('SightMarks'),user('Health'),user('ChargeDisplay'),user('Knock'),user('Cue')]),
        iff(pilot('HintsHidden'),card('keys',mid(-317.),midy(-326.)))
    ],[user('Header'),user('SightMarks'),user('ChargeDisplay'),user('Stance'),card('selectMap',mid(-302.),-85.)])
    return iff(pilot('InStory'),user('JourneyReadout'),iff(pilot('InGallery'),user('VisitSite'),modes))
def allcards():
    from site_hud import visit_cards
    from storyhud import interface
    return [readout(),health(),navigation(),instruction(),damage(),debrief(),*visit_cards(),*interface()]
def assets():
    if ARG not in ('logic','skip'):
        for k in ['Expedition','Transit','Guide']:tex('T_PS_'+k,D,'ui',GAME,True)


