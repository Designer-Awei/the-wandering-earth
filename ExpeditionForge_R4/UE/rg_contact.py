"""World-space ground cues and swept pulse paths. All hit adjudication uses
the same visibility trace as the scene's solid cover. No timer deals damage.
"""
from sector import *
import rg_breaker
from ps_audio import SFX
from ps_models import MAT
ATT=SFX+'/ATT_PS_Cargo'
D=me('StepSeconds');U=me('Unit');ROOT=actorpos()
ID=me('TacticalId');ARM=me('Focusing');DOWN=me('Dormant')
BURST=me('BurstLeft');RECENT=me('FlashAge');HITAGE=me('DamageClock')
CUE=me('FocusLevel')
def audio():
    attenuation=new(ATT,u.SoundAttenuation,u.SoundAttenuationFactory())
    s=get(attenuation,'attenuation')
    props(s,attenuate=True,spatialize=True,attenuation_shape_extents=V(440.,0.,0.),falloff_distance=3060.)
    props(attenuation,attenuation=s)
    save(attenuation)
def spatial(name,where,level,pitch=1.):
    return g('PlaySoundAtLocation',ref(tone(name)),where,rot(),level,pitch,0.,ref(ATT))
def cue(name,where,level,pitch=1.,fallback=None):
    code=name if AS.does_asset_exist(tone(name))else fallback
    if not code:return []
    return [spatial(code,where,level,pitch)if AS.does_asset_exist(ATT)else play(code,level,pitch)]
def pulse_sound():
    point=me('Erupt');gain=choose(gt(BURST,0),.228,.328);rate=plus(.944,mul(.05,m('Sin','salt')))
    if not all(AS.does_asset_exist(tone(k))for k in ('RaiderD1','RaiderD2')):
        return [spatial('IonD2',point,gain,rate)]
    out=[iff(eq(m('Percent_IntInt',me('Discharges'),2),0),spatial('RaiderD1',point,gain,rate),
             spatial('RaiderD2',point,gain,rate))]
    if AS.does_asset_exist(tone('RaiderDOff')):
        out.append(iff(both(le(BURST,0),gt(me('Distance'),1460.)),spatial('RaiderDOff',point,.146,1.013)))
    return out
def components(b):
    trail=prop(b,'DockPulse','Filament',False,True)
    props(trail,receives_decals=False,visible_in_ray_tracing=False,affect_distance_field_lighting=False,cast_hidden_shadow=False)
    flash=sub(b,'BurstLamp',u.PointLightComponent)
    flash.set_mobility(u.ComponentMobility.MOVABLE)
    props(flash,attenuation_radius=182.,source_radius=9.,cast_shadows=False,
        intensity_units=u.LightUnits.CANDELAS,affect_translucent_lighting=False)
    flash.set_light_color(u.LinearColor(1.,.441,.181,1.),False)
    flash.set_intensity(0.)
def initial():
    return [visible('DockPulse',False),tint('DockPulse',vector(1.,.248,.067)),mat('DockPulse','Power',7.96)]
def identify():
    # The HUD can show a hostile when their helmet is visible. Line of fire
    # is checked independently from the moving hand, not from the camera.
    return fn('ReadDockContact',
        put('Destination',plus(actorpos(U),vector(0.,0.,16.))),
        put('Distance',vsize(minus(me('Destination'),ROOT))),
        bind('eye',plus(ROOT,vector(0.,0.,minus(61.,mul(42.,me('FoldWeight')))))),
        bind('camera',call('PlayerCameraManager.GetCameraLocation',g('GetPlayerCameraManager',0))),
        put('AttackOrigin',plus(worldpos('Tool'),scale(user('GetActorForwardVector'),14.),vector(0.,0.,8.))),
        put('Indicator',me('AttackOrigin')),
        # The next team moves up when its near section goes quiet. Members
        # visible beyond their range can relocate without firing through cover.
        bind('recalled',either(both(eq(me('SquadNo'),2),ge(sattr('Losses'),1)),
            both(eq(me('SquadNo'),3),ge(sattr('Losses'),4)))),
        put('PostOrder',both(sattr('Alarm'),inv(DOWN),either(
            ge(sattr('DockZone'),me('SquadNo')),'recalled',lt(HITAGE,8.),lt(me('Distance'),1437.)))),
        put('Alert',both(me('PostOrder'),lt(me('Distance'),me('CloseRange')))),
        put('ClearSight',False),
        iff(me('Alert'),[
            bind('(res found)',sysop('LineTraceSingle',me('AttackOrigin'),me('Destination'),
                  q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(has hitstart a0 a1 contact n0 n1 norm surface who)',g('BreakHitResult','res')),
            put('ClearSight',both('found',m('EqualEqual_ObjectObject','who',U)))]),
        iff(both(sattr('Alarm'),lt(me('Distance'),3550.)),[
            increment('TagAge',D),
            iff(ge(me('TagAge'),.065),[
                put('TagAge',0.),
                bind('(cover obscured)',sysop('LineTraceSingle','eye','camera',q('TraceTypeQuery1'),False,'_',q('None'),True)),
                bind('(occluder inside t1 d1 at1 hitp axis1 axis2 mat1 blocker)',g('BreakHitResult','cover')),
                put('MarkVisible',either(inv('obscured'),m('EqualEqual_ObjectObject','blocker',U)))])
        ],put('MarkVisible',False)),
        iff(me('ClearSight'),put('OcclusionAge',0.),increment('OcclusionAge',D)))
def shoot():
    # The first pulse uses the committed position. Later pulses scatter around
    # that same point, even if the pilot has moved away or returned to cover.
    return fn('ReleaseDockPulse',
        put('FlashAge',0.),increment('Discharges'),
        put('Erupt',me('AttackOrigin')),
        bind('salt',plus(mul(m('Conv_IntToDouble',me('Discharges')),2.395),me('Offset'))),
        put('BurstClock',plus(.123,mul(.017,m('Sin','salt')))),
        bind('spread',choose(gt(BURST,0),plus(18.,least(42.,mul(me('Distance'),.012))),0.)),
        bind('dx',scale(user('GetActorRightVector'),mul('spread',m('Sin','salt')))),
        bind('dz',vector(0.,0.,mul('spread',m('Cos',mul('salt',1.328))))),
        bind('commit',plus(me('LockPoint'),'dx','dz')),
        bind('dir',normalize(minus('commit',me('Erupt')))),
        put('LaserEnd',plus(me('Erupt'),scale('dir',4580.))),
        bind('(contact0 impact)',sysop('LineTraceSingle',me('Erupt'),me('LaserEnd'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(obstacle initial delay distance loc spot n1 n2 material touched)',g('BreakHitResult','contact0')),
        put('SurfaceFound','impact'),
        iff('impact',[
            put('LaserEnd','spot'),rg_breaker.impact(),
            iff(m('EqualEqual_ObjectObject','touched',U),[
                put('SurfaceFound',False),increment('Confirmed'),
                g('ApplyDamage','touched',me('Force'),pc(),call('ActorComponent.GetOwner',me('Casing')),'_')
            ],iff(lt(vsize(minus('spot',actorpos(U))),647.),[
                spatial('D17Contact1','spot',.205,plus(1.16,mul(.175,m('Cos','salt'))))]))]),
        setattr0('ThreatTime',sattr('SequenceTime')),setattr0('LastHostile',me('Erupt')),
        *pulse_sound())
def press():
    cue=me('WarningTime')
    return fn('DockPressure',
        iff(either(inv(sattr('Alarm')),DOWN,lt(HITAGE,.205)),[
            put('Focusing',False),put('FocusLevel',0.),put('BurstLeft',0)
        ],[
            iff(gt(BURST,0),[
                increment('BurstClock',mul(-1.,D)),
                iff(le(me('BurstClock'),0.),[user('ReleaseDockPulse'),increment('BurstLeft',-1)])
            ],iff(ARM,[
                increment('LockTime',D),put('FocusLevel',clamp(div(me('LockTime'),cue))),
                iff(both(me('ClearSight'),lt(CUE,.722)),put('LockPoint',me('Destination'))),
                # Losing the target before commitment cancels the release.
                iff(both(inv(me('ClearSight')),lt(CUE,.462)),[
                    put('Delay',.315),put('Focusing',False),put('FocusLevel',0.)],
                    iff(ge(CUE,1.),[
                        put('Focusing',False),put('FocusLevel',0.),
                        user('ReleaseDockPulse'),
                        put('BurstLeft',m('SelectInt',2,1,either(eq(me('SquadNo'),2),eq(ID,7),eq(ID,1)))),
                        put('Delay',plus(me('Period'),mul(.233,m('Cos',plus(me('Clock'),me('Offset')))))),
                        put('PostRest',least(me('PostRest'),.311))]))
            ],[
                iff(me('Alert'),increment('Delay',mul(-1.,D))),
                bind('aligned',gt(dot(user('GetActorForwardVector'),normalize(minus(me('Destination'),ROOT))),.766)),
                iff(both(me('Alert'),me('ClearSight'),'aligned',le(me('Delay'),0.),
                    lt(me('Shock'),.17),lt(me('FoldWeight'),.24),
                    ge(sattr('SequenceTime'),sattr('DockTurnTime'))),[
                    put('Focusing',True),put('LockTime',0.),put('LockPoint',me('Destination')),
                    setattr0('DockTurnTime',plus(sattr('SequenceTime'),.489)),
                    setattr0('DockLastSlot',ID),
                    spatial('D17Wind',me('Indicator'),.364,plus(.967,mul(.059,m('Sin',me('Offset')))))])
            ]))
        ]))
def effects():
    return fn('IncomingLight',
        iff(lt(RECENT,.127),[
            bind('toEnd',minus(me('LaserEnd'),me('Erupt'))),
            bind('length',vsize('toEnd')),
            bind('head',clamp(plus(.117,div(RECENT,.051)),0.,1.234)),
            bind('last',clamp(minus('head',.237))),
            bind('run',mul('length',minus(least('head',1.),'last'))),
            bind('startPos',plus(me('Erupt'),scale('toEnd','last'))),
            visible('DockPulse',both(gt('run',5.),lt(RECENT,.063))),
            at('DockPulse','startPos',m('MakeRotFromX','toEnd'),True),
            component('DockPulse','SetWorldScale3D',vector(peak(1.,'run'),.583,.583)),
            component('BurstLamp','K2_SetWorldLocation',me('Erupt'),False,False),
            call('LightComponent.SetIntensity',me('BurstLamp'),mul(36.,clamp(minus(1.,div(RECENT,.083))))),
            put('AfterPulse',True)
        ],iff(me('AfterPulse'),[
            visible('DockPulse',False),put('AfterPulse',False),
            call('LightComponent.SetIntensity',me('BurstLamp'),0.)])))
def funcs():return [identify(),shoot(),press(),effects()]

