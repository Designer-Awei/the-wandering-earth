"""Short tool events in local space and three independent, persistent world contacts."""
from sector import *
from ps_models import MAT
dt=me('StepSeconds');age=me('PulseAge');ion=me('IsIon')
tp=both(me('ThirdPerson'),inv(me('CameraClose')))
cells=['A','B','C']
def cards():
    for k,v in [('Blink','Flash'),('Mist','Vapor')]:
        for j in ['Hand','Body']:yield j+k,v
    for i in cells:
        yield 'Chip'+i,'Sparks';yield 'Dust'+i,'Vapor'
    for i in ['Port','Starboard']:yield 'Wake'+i,'Vapor'
def declare(p):
    vars0(p,' '.join('Time'+i for i in cells)+' HazePhase FlareTwist VentCycle VentHeat','17   Plumes')
    vars0(p,' '.join('Origin'+i for i in cells),'17   Plumes',VEC,None)
    vars0(p,' '.join('Tilt'+i for i in cells),'17   Plumes',ROT,None)
def mount(bp):
    plane=load('/Engine/BasicShapes/Plane',u.StaticMesh)
    for name,kind in cards():
        c=sub(bp,name,u.StaticMeshComponent);c.set_static_mesh(plane)
        c.set_material(0,load(MAT+'/M_PS_'+kind));nocollide(c)
        props(c,cast_dynamic_shadow=False,cast_shadow=False,receives_decals=False,hidden_in_game=True,visible_in_ray_tracing=False,affect_distance_field_lighting=False)
        if name.startswith('Hand'):first(c)
    for name in ['Glint','SurfaceGlint']:
        c=sub(bp,name,u.PointLightComponent)
        props(c,cast_shadows=False,intensity=0.,attenuation_radius=105. if name=='Glint'else 147.,source_radius=4.,indirect_lighting_intensity=0.,volumetric_scattering_intensity=.028,light_color=u.Color(233,238,255,255) if name=='Glint'else u.Color(255,210,148,255))
def setlamp(name,n):return call('LightComponent.SetIntensity',me(name),n)
def connect():
    tasks=[]
    for k in ['Blink','Mist']:
        for j,c in [('Hand','Emitter'),('Body','Pack')]:
            tasks.append(attach(j+k,c,'None'))
    for name in ['Port','Starboard']:tasks.append(attach('Wake'+name,'FlightPack','None'))
    return tasks
def clear():
    return fn('ClearPlumes',*(visible(k,False)for k,c in cards()),
        *(put('Time'+i,3.) for i in cells),put('HazePhase',1.),put('VentCycle',.19),put('VentHeat',0.),
        setlamp('Glint',0.),setlamp('SurfaceGlint',0.))
def xl(k,d):
    return component(k,'SetRelativeScale3D',vector(d,d,1.))
def prime():
    def born(i):
        return [
            put('Time'+i,0.),put('Origin'+i,plus(me('RayEnd'),mul('towards',2.4))),
            put('Tilt'+i,m('ComposeRotators',rot(0.,m('RandomFloatInRange',-176.,170.)),m('MakeRotFromZ','towards'))),
            xl('Chip'+i,mul(choose(ion,.99,.844),m('RandomFloatInRange',.87,1.22),'elevate')),
            xl('Dust'+i,mul(choose(ion,1.39,1.18),'elevate')),
            mat('Chip'+i,'Power',m('RandomFloatInRange',3.03,5.14)),
            mat('Dust'+i,'Power',choose(me('InSpace'),.291,.669))]
    return fn('LandSpark',
        bind('towards',normalize(minus(me('RayOrigin'),me('RayEnd')))),
        bind('elevate',clamp(plus(.84,div(vsize(minus(me('RayEnd'),me('RayOrigin'))),2942.)),.924,2.24)),
        bind('channel',m('Percent_IntInt',me('TotalPulses'),3)),
        iff(eq('channel',0),born('A'),iff(eq('channel',1),born('B'),born('C'))),
        user('SurfaceSound'))
def start():
    return fn('NewGlint',
        put('FlareTwist',m('RandomFloatInRange',-177.,177.)),
        iff(gt(me('HazePhase'),.714),put('HazePhase',0.)),
        iff(me('SurfaceFound'),user('LandSpark')),
        put('FXEnabled',True))
def contact(i):
    clock=me('Time'+i)
    def board(k,s,r):
        n=k+i
        loc=me('Origin'+i)
        if k=='Dust':loc=plus(loc,mul(user('GetActorUpVector'),mul(28.,clock)))
        return iff(lt(clock,s),[
            visible(n,True),at(n,loc,me('Tilt'+i),True),
            mat(n,'Phase',clamp(div(clock,s)))],visible(n,False))
    return fn('Contact'+i,iff(lt(clock,.602),[board('Chip',.284,1.),board('Dust',.49,1.),increment('Time'+i,dt)]))
def nozzle(person):
    gloss='Hand' if person else 'Body'
    n=gloss+'Blink';v=gloss+'Mist'
    see=inv(tp)if person else tp
    x=choose(ion,25.1,49.2);z=choose(ion,13.5,15.5)
    gap=mix(1.,.67,me('Zoom'))if person else 1.
    phase=me('HazePhase')
    return fn(gloss+'Light',
        iff(both(see,lt(age,.082)),[
            visible(n,True),
            at(n,vector(x,0.,z),compose(rot(90.,0.,0.),rot(0.,me('FlareTwist')))),
            xl(n,mul(choose(ion,.443,.359) if person else choose(ion,.693,.547),gap)),
            mat(n,'Power',mul(gap,3.16 if person else 5.21)),
            tint(n,vector(choose(ion,1.53,1.22),choose(ion,.73,1.),choose(ion,.26,.945))),
            mat(n,'Phase',div(age,.082))],visible(n,False)),
        iff(both(see,lt(phase,.982)),[
            visible(v,True),
            at(v,vector(plus(x,mul(phase,10.)),mul(phase,3.5),plus(z,mul(phase,8.))),rot(90.,0.,0.)),
            xl(v,mul(.48 if person else .732,gap)),mat(v,'Phase',phase),mat(v,'Power',mul(gap,choose(me('InSpace'),.252,.58)))],
            visible(v,False)))
def trail():
    t=me('VentCycle')
    def stream(j,side):
        k='Wake'+j;ph=roll(plus(t,.41 if side>0 else .0))
        return [visible(k,True),at(k,vector(minus(-35.,mul(ph,57.)),mul(side,plus(20.,mul(9.,ph))),minus(-14.,mul(ph,9.))),
            compose(rot(90.,0.,0.),rot(0.,side*54.))),
            xl(k,mul(.80,plus(.51,me('VentHeat')))),
            mat(k,'Phase',ph),mat(k,'Power',mul(1.046,me('VentHeat')))]
    return fn('Radiator',
        sm('VentHeat',choose(me('InSpace'),peak(mul(me('ThrustAlpha'),minus(1.,me('BrakeAlpha'))),mul(me('BrakeAlpha'),clamp(div(me('DriftSpeed'),421.)))),0.),9.2),
        iff(both(me('InSpace'),tp,ne(me('SiteId'),2),gt(me('VentHeat'),.018)),[
            put('VentCycle',roll(plus(t,mul(dt,mix(1.338,2.87,me('VentHeat')))))),
            *stream('Port',-1.),*stream('Starboard',1.)],
            [visible('WakePort',False),visible('WakeStarboard',False)]))
def after():
    glow=clamp(minus(1.,div(age,.061)))
    return fn('Afterglow',
        iff(me('FXEnabled'),[
            user('BodyLight'),user('HandLight'),
            iff(lt(age,.071),[
                component('Glint','K2_SetWorldLocation',me('RayStart'),False,True),
                setlamp('Glint',mul(glow,choose(ion,7.31,3.89))),
                iff(me('SurfaceFound'),[
                    component('SurfaceGlint','K2_SetWorldLocation',plus(me('RayEnd'),scale(me('SurfaceAxis'),18.)),False,True),
                    setlamp('SurfaceGlint',mul(glow,choose(ion,14.,8.5)))],setlamp('SurfaceGlint',0.))],
                [setlamp('Glint',0.),setlamp('SurfaceGlint',0.)]),
            *(user('Contact'+i)for i in cells),
            increment('HazePhase',mul(dt,2.264)),
            iff(gt(age,.64),put('FXEnabled',False))]),user('Radiator'))
def funcs():
    return [clear(),prime(),start(),nozzle(False),nozzle(True),*(contact(i)for i in cells),trail(),after()]