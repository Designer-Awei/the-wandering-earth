"""Original Station 07 defence mount. The only magazine owner is this map actor.
A confirmed release spends exactly one round. Leaving, failing a charge or opening
the manual does not duplicate, reset or destroy a round which has left the muzzle.
"""
from rv_fx import *
from story import ramp,lerp
import bs_target as target,bs_sfx as audio,bs_flash as fx,ap_mount as banks
from bs_target import CH,INFLIGHT,TARGET,K,Q,TIP,D,W,L,DELAY as H,STROKE as B
import bastion_plan as plan
import gun_schema as kit
SELF=call('ActorComponent.GetOwner',me('Foot'))
M=sattr('BastionCrewed');ARMED=sattr('BastionPermit');R=me('Remaining');N=me('Spent')
TRIG=sattr('BastionTrigger');COOL=me('Cooldown');G=me('WasCrewed');V=me('Voltage')
def declare():
    actor=BL.get_object_reference_type(u.Actor)
    p={'RouteNode':(sceneclass(NODE),None,'Station 07')}
    audio.declare(p)
    vars0(p,'VanguardAtRelease','Firing line',INT,0)
    vars0(p,'Candidate Tracked','Firing line',actor,None)
    vars0(p,'Remaining Spent Strikes ImpactTally Points SquadHits MachineHits NodeHits FlagHits AuxHits CoreHits ShotClass CandidateType TrackClass TraceKind Refusals','Power magazine',INT,0)
    vars0(p,'SaidRadioReady SaidRadioCount BusPaused WasCrewed Cycled EmptyCue ValidLock Winding InTransit Overload CoreShot Relayed0 Relayed1 Relayed2 Armed ReadyLock InRelease','Power magazine',FLAG,False)
    vars0(p,'Cursor HitOffset Launch Nozzle TrackNormal Destination Ordnance Epicentre Jumper0 Jumper1 Jumper2','Firing line',VEC,None)
    vars0(p,'CapacitorTemp FluxSwing GaugeLeft GaugeRight WordGap StepSeconds BestDot ContactAge Elapsed PressureAge FlightTime TimeToHit Travel Voltage Cooldown Radius InfantryRadius DryAge ServoYaw ServoPitch Recoil BusWeight RestTime','Mechanics')
    return p
def configure(bp):
    for name,parent,k,loc in kit.PARTS:
        c=sub(bp,name,u.StaticMeshComponent,parent or '')
        assert AS.does_asset_exist(kit.MESHES[k]),k
        c.set_static_mesh(load(kit.MESHES[k]))
        c.set_mobility(u.ComponentMobility.MOVABLE)
        nocollide(c)
        props(c,relative_location=u.Vector(*loc),cast_shadow=name not in ('Gloves','Flux','Therm','Ready1','Ready2','Ready3'),cast_hidden_shadow=False,
              visible_in_ray_tracing=False,affect_distance_field_lighting=False,hidden_in_game=name=='Gloves',
              can_ever_affect_navigation=False,receives_decals=False)
    banks.setup(bp);fx.config(bp);audio.config(bp)
def install():
    return ev('self.ReceiveBeginPlay',*routequery(),bind('pilot',g('GetPlayerCharacter',0)),
        iff(isvalid('pilot'),user('AddTickPrerequisiteActor','pilot')),
        put('Remaining',plan.LIMIT),put('Spent',0),put('Elapsed',40.),put('ContactAge',40.),put('DryAge',40.),put('Cycled',True),
        *banks.start(),
        # Also reparent instances authored before the recoil isolators were fitted.
        component('Gloves','K2_AttachToComponent',me('Handles'),q('None'),*[q('SnapToTarget')]*3,False),
        visible('Gloves',False),*fx.init(),*audio.boot(),
        iff(isvalid(me('RouteNode')),[setattr0('BatteryUnit',SELF),setattr0('BastionCount',R),
            setattr0('BastionElapsed',L),setattr0('BastionHitAge',H),setattr0('BastionAvailable',True)]))
def needles():
    if not hasattr(kit,'NEEDLES'):return []
    # The inductive meter collapses at discharge. The second tracks the heat soak
    # of the armature; its peak accumulates if the gun cycles quickly.
    return [
        bind('flux',plus(-103.,mul(66.,clamp(div(m('Conv_IntToDouble',R),float(plan.LIMIT)))),mul(151.,V),mul(-41.,minus(1.,ramp(L,.021,.753))))),
        sm('FluxSwing',clamp('flux',-124.,119.),15.1),
        bind('surge',mul(7.6,m('Sin',mul(L,42.1)),minus(1.,ramp(L,.058,.546)))),
        sm('GaugeLeft',plus(me('FluxSwing'),'surge'),18.41),
        sm('CapacitorTemp',0.,.0417,True),
        sm('GaugeRight',plus(-94.,mul(205.,me('CapacitorTemp')),mul(.63,'surge')),7.1),
        at('Flux',vector(*kit.NEEDLES[0]),rot(kit.NEEDLE_PITCH,0.,me('GaugeLeft'))),
        at('Therm',vector(*kit.NEEDLES[1]),rot(kit.NEEDLE_PITCH,0.,me('GaugeRight'))),
        mat('Flux','Power',plus(1.23,mul(.92,V))),mat('Therm','Power',plus(1.24,mul(.93,me('CapacitorTemp')))),
        tint('Flux',vector(.19,.814,.906)),tint('Therm',vector(.979,.47,.103))]
def hardware():
    parts=banks.cycle()
    return fn('Traverse',
        iff(ne(M,G),[put('WasCrewed',M),put('RestTime',0.),iff(M,audio.blast('Lock'),audio.blast('Exit'))]),
        increment('RestTime',D),
        iff(M,[put('ServoYaw',sattr('BastionYaw')),put('ServoPitch',sattr('BastionPitch'))],
            [sm('ServoYaw',0.,42.,True),sm('ServoPitch',0.,33.,True)]),
        at('Yaw',vector(*kit.YAW),rot(0.,me('ServoYaw'))),
        at('Pitch',vector(*kit.PITCH),rot(me('ServoPitch'))),
        visible('Gloves',both(M,ge(sattr('BastionPhase'),.675),ARMED)),
        bind('dir',forward(rot(me('ServoPitch'),me('ServoYaw')))),
        put('Recoil',mul(ramp(L,-.018,.057),minus(1.,ramp(L,.121,1.057)))),
        move('Handles',vector(mul(-kit.HANDLE_TRAVEL,ramp(L,0.,kit.HANDLE_RISE),
                    minus(1.,ramp(L,kit.HANDLE_RISE,kit.HANDLE_RELEASE))),0.,0.)),
        move('Slide',vector(mul(-kit.RECOIL,me('Recoil')),0.,0.)),
        put('Nozzle',plus(vector(*plan.PIVOT),scale('dir',minus(kit.FLASH[0],mul(kit.RECOIL,me('Recoil')))))),
        *parts,*needles())
def engage():
    return fn('SealRound',put('Winding',True),put('PressureAge',0.),put('DryAge',4.),
        put('Tracked',me('Candidate')),put('TrackClass',me('CandidateType')),
        put('HitOffset',minus(me('Cursor'),actorpos(me('Candidate')))),*audio.charge(True))
def abort():
    return fn('Uncouple',put('Winding',False),put('PressureAge',0.),put('DryAge',0.),*audio.charge(False))
def depart():
    return fn('ExitRail',
        # One commit. No other function changes Remaining during play.
        put('Winding',False),put('InTransit',True),put('Cycled',False),put('PressureAge',0.),
        put('ShotClass',K),put('VanguardAtRelease',W),put('Elapsed',0.),put('Travel',0.),put('TimeToHit',0.),put('Cooldown',plan.CYCLE),
        put('Launch',me('Nozzle')),put('Ordnance',me('Launch')),put('Destination',me('Cursor')),
        put('TrackNormal',normalize(minus(TIP,me('Launch')))),
        put('FlightTime',clamp(div(vsize(minus(TIP,me('Launch'))),28300.),.254,.698)),
        put('CapacitorTemp',clamp(plus(me('CapacitorTemp'),.584))),
        put('Remaining',minus(R,1)),increment('Spent'),audio.fire())
def lock():
    return fn('CheckTrigger',
        bind('active',both(M,ARMED,ist(W,[1,2,3]),inv(sattr('Severed')))),
        bind('available',both('active',le(COOL,.0),gt(R,0),inv(CH),inv(INFLIGHT))),
        put('Armed','available'),
        iff(CH,[
            iff(both('active',me('ValidLock'),gt(R,0)),[
                increment('PressureAge',D),iff(ge(B,plan.CHARGE-.000001),user('ExitRail'))],user('Uncouple'))],
            iff(both(M,ARMED,TRIG,inv(INFLIGHT)),[
                iff(both('available',gt(me('CandidateType'),0)),user('SealRound'),
                    iff(gt(me('DryAge'),.36),[
                        increment('Refusals'),put('DryAge',0.),audio.blast('Dry',choose(gt(R,0),.66,1.))]))])),
        put('Voltage',clamp(div(B,plan.CHARGE))))
def travel():
    return fn('ShotSweep',
        increment('TimeToHit',D),
        iff(me('ValidLock'),put('Destination',me('Cursor'))),
        put('Travel',clamp(div(me('TimeToHit'),me('FlightTime')))),
        put('Ordnance',lerp(me('Launch'),TIP,me('Travel'))),
        iff(ge(me('Travel'),.99999),user('Terminus')))
def publish():
    return fn('ReportBattery',
        setattr0('BastionCount',R),setattr0('BastionSpent',N),
        setattr0('BastionStrikes',me('Strikes')),setattr0('BastionScore',me('ImpactTally')),setattr0('BastionTotal',me('Points')),
        setattr0('BastionDrones',me('MachineHits')),setattr0('BastionTroops',me('SquadHits')),
        setattr0('BastionFrigates',me('FlagHits')),setattr0('BastionSystems',plus(me('NodeHits'),me('CoreHits'))),
        setattr0('BastionDry',me('Refusals')),setattr0('BastionNoLock',lt(me('DryAge'),.63)),
        setattr0('BastionRunning',me('Armed')),setattr0('BastionCharging',CH),setattr0('BastionAirborne',INFLIGHT),
        setattr0('BastionCharge',V),setattr0('BastionElapsed',L),setattr0('BastionHitAge',H),
        setattr0('BastionPoint',TIP),setattr0('BastionPayload',Q),setattr0('BastionBurst',me('Overload')),
        setattr0('BastionLast',me('CoreShot')),setattr0('BastionReload',COOL),
        setattr0('BastionCycling',minus(1.,clamp(div(COOL,plan.CYCLE)))),
        bind('thrust',minus(1.,ramp(L,.021,.365))),
        bind('backblast',minus(1.,ramp(H,.054,.497))),
        setattr0('BastionFlash','thrust'),setattr0('BastionShock','backblast'),
        setattr0('BastionPressure',peak(mul(.938,ramp(V,.364,.939)),peak(minus(1.,ramp(L,.26,1.28)),minus(1.,ramp(H,.31,1.69))))))
def tick():
    return ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),iff(isvalid(me('RouteNode')),[
        audio.pause(),iff(inv(either(sattr('Paused'),sattr('Broken'))),[
            increment('Elapsed',D),increment('ContactAge',D),increment('DryAge',D),
            put('Cooldown',peak(0.,minus(COOL,D))),
            user('Traverse'),user('TargetDesignator'),
            iff(INFLIGHT,user('ShotSweep')),user('CheckTrigger'),
            iff(both(me('Overload'),lt(H,1.36)),user('Waveguide')),
            user('ReportBattery'),user('CabinChannel'),user('OrbitalScore'),user('ContactMix'),
            user('Induction'),iff(lt(L,.96),user('BarrelWake')),
            iff(lt(L,1.91),user('Accelerator')),
            iff(lt(H,3.84),user('SpallVolume'))])]))
def run():
    p=declare()
    functions0=[hardware(),engage(),abort(),depart(),lock(),travel(),publish(),*target.funcs(),*fx.allfx(),audio.impact(),audio.score(),audio.duck(),audio.dispatch()]
    bp=setupbp(plan.BS,u.Actor,p,graphlabels(functions0));configure(bp);build(bp)
    result=graph(bp,form(functions0+[install(),tick()]))
    configure(bp);defaults(bp,p);props(cdo(bp),tags=[u.Name('PS_Bastion')]);save(bp)
    return dict(path=plan.BS,length=len(result),functions=graphlabels(functions0),parts=len(kit.PARTS))
