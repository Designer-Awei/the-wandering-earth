from sector import *
def run():
    params=initialize(None)
    b=setupbp(NODE,u.Actor,params)
    def config():
        cube=sub(b,'Containment',u.BoxComponent)
        cube.set_collision_profile_name('BlockAllDynamic');cube.set_box_extent(V(99.5,71.,81.),False)
        props(cube,relative_location=V(0.,0.,81.),hidden_in_game=True,generate_overlap_events=False,can_ever_affect_navigation=False)
        d=debug_mesh(b,'Locator','Portal',(0,0,0),(1.,1.,1.))
        d.set_visibility(False)
        wp=debug_mesh(b,'Vehicle','Clock',(0,0,0),(1.,1.,1.))
        defaults(b,params)
    config()
    s=graph(b,form([ev('self.ReceiveBeginPlay',put('Position',actorpos()),visible('Locator',False),visible('Vehicle',both(inv(me('IsVacuum')),eq(me('Chapter'),0))),user('SetActorEnableCollision',both(inv(me('IsVacuum')),eq(me('Chapter'),0))),tint('Locator',vector(.015,.818,1.)),mat('Locator','Power',3.),tint('Vehicle',vector(.015,.818,1.)),mat('Vehicle','Power',3.))]))
    config();save(b)
    return dict(name=NODE,size=len(s))

