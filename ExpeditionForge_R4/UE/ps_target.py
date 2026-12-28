"""Course beacon. Reusable instance parameters for sliding, drifting and static challenges."""
from actions import *
def run():
    p={}
    for name,v,helptext in [('SweepWidth',0.,'Travel in centimetres each side'),('VerticalDrift',0.,'Vertical travel'),('SweepRate',.81,'Radians per second'),('PhaseLead',0.,'Phase offset')]:
        p[name]=(REAL,v,'Motion',helptext,True)
    p['Gold']=(FLAG,False,'Appearance','Use amber display',True)
    
    p['Origin']=(BL.get_struct_type(u.Vector.static_struct()),None,'State')
    p['GlowAge']=(REAL,1.,'State')
    p['Clock']=(REAL,0.,'State')
    p['Flashed']=(FLAG,False,'State')
    bp=setupbp(TARGET,u.Actor,p,['ShowMark','Standby','Score','Travel'])
    sphere=sub(bp,'Disk',u.SphereComponent)
    prop(bp,'Beacon','Gate')
    def parts():
        sphere=sub(bp,'Disk',u.SphereComponent)
        sphere.set_sphere_radius(41.,False)
        sphere.set_collision_profile_name('BlockAllDynamic')
        props(sphere,hidden_in_game=True,generate_overlap_events=False)
        props(prop(bp,'Beacon','Gate'),cast_hidden_shadow=False)
        defaults(bp,p)
    parts()
    source=[ev('self.ReceiveBeginPlay',put('Origin',user('K2_GetActorLocation')),user('Standby'),user('Travel')),
        ev('self.ReceiveTick',increment('GlowAge','DeltaSeconds'),increment('Clock','DeltaSeconds'),iff(both(me('Flashed'),ge(me('GlowAge'),.21)),user('Standby')),user('Travel')),
        fn('Standby',put('Flashed',False),iff(me('Gold'),tint('Beacon',vector(1.,.293,.034)),tint('Beacon',vector(.034,.773,1.))),mat('Beacon','Power',2.45)),
        fn('ShowMark',put('Flashed',True),tint('Beacon',vector(.328,1.,.417)),mat('Beacon','Power',6.9)),
        fn('Score',put('GlowAge',0.),user('ShowMark')),
        fn('Travel',
            bind('phase',plus(mul(me('Clock'),me('SweepRate')),me('PhaseLead'))),
            bind('push',mul(12.,clamp(minus(1.,div(me('GlowAge'),.24))),m('Sin',mul(clamp(div(me('GlowAge'),.24)),3.1415926)))),
            bind('sway',mul(me('SweepWidth'),m('Sin','phase'))),
            bind('drift',mul(me('VerticalDrift'),m('Sin',plus(mul('phase',1.387),.27)))),
            user('K2_SetActorLocation',plus(me('Origin'),vector('push','sway','drift')),False,False))]
    out=graph(bp,form(source))
    parts();save(bp)
    return dict(nodes=len(out),asset=TARGET)

