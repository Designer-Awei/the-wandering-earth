"""Pilot comfort. Use the current relay roster and the last presented camera to assist deliberate ADS.
No effects on the hit tests or input when walking, looking around, using a fixed seat, or framing a photo.
"""
from sector import *
from ps_models import MAT
from eva_plan import SQUAD
from rg_layout import ENEMIES as DOCK_CREW
def declare(p):
    tag='24   Visual assistance'
    p['SightStrength']=(REAL,.84,tag,'View pull while aiming. Set to zero for manual control.',True)
    p['SightCone']=(REAL,3.65,tag,'Initial radius, in degrees',True)
    p['SightPaintedWave']=(INT,-2,tag)
    vars0(p,'SightSlot SightLast SightWinner SightCount',tag,INT,0)
    vars0(p,'SightEye SightCheck SightSpot SightAxis',tag,VEC,None)
    vars0(p,'SightView',tag,ROT,None)
    vars0(p,'SightForce SightBest SightDX SightDY SightFade SightRadius SightTintAge',tag)
    vars0(p,'SightCoupled SightReady',tag,FLAG,False)
    actor=BL.get_object_reference_type(u.Actor)
    vars0(p,'SightCandidate SightOwner',tag,actor,None)
def light(cls,handle,key,ally,reach):
    o=call(cls+'.'+key,handle)
    return [call('MeshComponent.SetOverlayMaterial',o,ref(MAT+('/M_PS_EscortEdge'if ally else'/M_PS_ContactEdge')),False,0),
            call('MeshComponent.SetOverlayMaterialMaxDrawDistance',o,reach)]
def tint_roster():
    deck=[]
    for i in range(1,len(DOCK_CREW)+1):
        a='crew'+str(i)
        deck.extend([bind(a,cast(FOE,sattr('DockGuard'+str(i)))),
            iff(isvalid(a),light(FOE,a,'RigBody',False,3810.))])
    walker=GAME+'/BP_PS_Benben'
    deck.extend([bind('guide',cast(walker,g('GetActorOfClass',classpath(walker)))),
        iff(isvalid('guide'),[v for k in ['Chassis','Platform','OpticalHead']for v in light(walker,'guide',k,True,3520.)])])
    def suits(side):
        roster=[]
        for i in range(1,9):
            a='suit'+str(i)
            roster.extend([bind(a,cast(SQUAD,sattr('Eva'+side+str(i)))),
                    iff(isvalid(a),light(SQUAD,a,'RigBody',side=='Blue',11130.))])
        return fn('Colour'+side,*roster)
    ore=[]
    for i in range(1,8):
        a='drone'+str(i)
        ore.extend([bind(a,cast(RAIDER,sattr('Contact'+str(i)))),
                iff(isvalid(a),light(RAIDER,a,'Frame',False,17640.))])
    return [fn('CargoEdge',*deck),suits('Red'),suits('Blue'),fn('FleetEdge',*ore),
        fn('IdentifyUnits',
            iff(inv(me('SightReady')),[
                iff(eq(me('Chapter'),2),user('CargoEdge'),[user('ColourRed'),user('ColourBlue')]),
                put('SightReady',True)]),
            iff(both(eq(me('Chapter'),4),me('ThreatActive'),gt(me('RaidWave'),0)),[
                iff(ne(me('SightPaintedWave'),me('RaidWave')),[
                    put('SightPaintedWave',me('RaidWave')),put('SightTintAge',0.)]),
                iff(lt(me('SightTintAge'),4.6),[
                    bind('before',me('SightTintAge')),
                    increment('SightTintAge',me('StepSeconds')),
                    iff(either(*(both(lt('before',x),ge(me('SightTintAge'),x))for x in (.177,1.11,2.96,4.54))),user('FleetEdge'))])]))]
def evaluate():
    # Compare the cosine of the angular error. A small hysteresis on the previous slot
    # prevents the player's view jumping between two passing silhouettes.
    return fn('CompareSight',
        bind('delta',minus(me('SightCheck'),me('SightEye'))),
        bind('distance',vsize('delta')),
        bind('alignment',dot(me('SightAxis'),normalize('delta'))),
        bind('old',eq(me('SightLast'),me('SightSlot'))),
        bind('radius',mul(me('SightCone'),choose('old',1.21,1.))),
        bind('cost',plus('alignment',choose('old',.000327,0.))),
        iff(both(gt('distance',68.),lt('distance',choose(me('InSpace'),16200.,3590.)),
                 gt('alignment',m('DegCos','radius')),gt('cost',me('SightBest'))),[
            put('SightWinner',me('SightSlot')),put('SightBest','cost'),
            put('SightOwner',me('SightCandidate')),put('SightSpot',me('SightCheck')),
            put('SightRadius','radius')]))
def candidates(cls,name,prefix,start,count):
    rows=[]
    for i in range(1,count+1):
        a='candidate'+str(i)
        def val(k):return call(cls+'.'+k,a)
        gate=[inv(val('Dormant')),val('MarkVisible')]
        if cls==FOE:
            point=plus(actorpos(a),vector(0.,0.,minus(24.,mul(41.,val('FoldWeight')))))
        elif cls==RAIDER:
            gate.extend([val('Targetable'),eq(val('Squadron'),me('RaidWave')),
                         either(ne(val('Design'),5),ge(me('ShieldLoss'),3))])
            point=actorpos(a)
        else:
            point=actorpos(a)
            gate.extend([val('Attackable'),inv(val('Allied')),val('InPlay')])
        rows+=[bind(a,cast(cls,sattr(prefix+str(i)))),
               iff(isvalid(a),iff(both(*gate),[put('SightCandidate',a),put('SightSlot',start+i),
                  put('SightCheck',point),user('CompareSight')]))]
    return fn('Check'+name,*rows)
def inset():
    return fn('SightRefinement',
        bind('ray',normalize(minus(me('SightSpot'),me('SightEye')))),
        bind('ahead',peak(.001,dot('ray',me('SightAxis')))),
        bind('angleX',m('DegAtan2',dot('ray',right(me('SightView'))),'ahead')),
        bind('angleY',m('DegAtan2',dot('ray',up(me('SightView'))),'ahead')),
        bind('error',m('Sqrt',plus(mul('angleX','angleX'),mul('angleY','angleY')))),
        bind('drag',clamp(div(minus(me('SightRadius'),'error'),mul(.596,me('SightRadius'))))),
        bind('manual',mul(me('LookScale'),plus(ab(me('MouseDX')),ab(me('MouseDY'))))),
        bind('give',clamp(minus(1.,div('manual',1.948)))),
        bind('engage',mul(clamp(me('SightStrength')),'drag','give',clamp(mul(me('Zoom'),1.24)))),
        bind('step',least(.033333,me('StepSeconds'))),
        bind('amount',mul('engage',least(mul(12.35,'step'),div(mul(17.2,'step'),peak(.1,'error'))),
            clamp(div(minus('error',.102),.432)))),
        put('SightDX',mul('angleX','amount')),put('SightDY',mul('angleY','amount')),
        put('SightLast',me('SightWinner')),put('SightCoupled',gt('engage',.018)),
        put('SightForce','engage'),
        iff(gt('engage',.012),increment('SightCount')))
def clearshot():
    # Check the view occlusion right now, even if a unit marked itself visible
    # during the previous sensor update. One short-circuit trace, never a retarget through cover.
    return fn('ValidateSight',
        bind('(occlusion blocks)',sysop('LineTraceSingle',me('SightEye'),me('SightSpot'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(hit inside progress len0 position point normal surface material what)',g('BreakHitResult','occlusion')),
        iff(either(inv('blocks'),m('EqualEqual_ObjectObject','what',me('SightOwner'))),user('SightRefinement')))
def update():
    ground=both(eq(me('Chapter'),2),eq(me('Checkpoint'),1))
    space=both(eq(me('Chapter'),4),eq(me('Checkpoint'),7),me('ThreatActive'),inv(me('FleetOver')))
    usable=both(me('HoldAim'),gt(me('Zoom'),.121),gt(me('SightStrength'),.001),
        inv(either(*(me(k)for k in 'OnBastion FlightHold PhotoBusy PhotoKey PostcardOpen Downed Delivered InCut JumpQueued InBriefing QuietZone FreezePose ObserverCamera OrbitActive Reloading Changing Sprinting Recapture'.split()))),
        lt(me('OrbitAlpha'),.13),lt(me('Stowed'),.075),either(ground,space))
    return fn('SightResponse',
        put('SightDX',0.),put('SightDY',0.),put('SightForce',0.),put('SightCoupled',False),
        iff(both(me('InStory'),ist(me('Chapter'),[2,4]),isvalid(me('RouteNode'))),[
            iff(gt(me('OpTime'),.135),user('IdentifyUnits')),
            iff(usable,[
                bind('camera',g('GetPlayerCameraManager',0)),
                put('SightEye',call('PlayerCameraManager.GetCameraLocation','camera')),
                put('SightView',call('PlayerCameraManager.GetCameraRotation','camera')),
                put('SightAxis',forward(me('SightView'))),
                put('SightWinner',0),put('SightBest',-1.),
                iff(ground,user('CheckAisle'),[user('CheckOrbit'),user('CheckSuits')]),
                iff(gt(me('SightWinner'),0),user('ValidateSight')),
                iff(inv(me('SightCoupled')),put('SightLast',0))],
                put('SightLast',0))]))
def functions0():
    return [*tint_roster(),evaluate(),candidates(FOE,'Aisle','DockGuard',0,len(DOCK_CREW)),
        candidates(RAIDER,'Orbit','Contact',10,7),candidates(SQUAD,'Suits','EvaRed',20,8),inset(),clearshot(),update()]
