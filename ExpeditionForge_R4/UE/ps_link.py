from sector import *
from sites import *
def run():
    p={'SequenceID':(INT,0,'Route','Physical station in the sequence, zero based',True),
       'RouteNode':(sceneclass(NODE),None,'Route')}
    vars0(p,'Linked','Route',FLAG,False);vars0(p,'Age Ping PulseAge','Route')
    b=setupbp(LINK,u.Actor,p)
    def configure():
        link=debug_mesh(b,'Dish','Portal',(0,0,0),(1.,1.,1.))
        flash=prop(b,'Transfer','Wave',False,True)
        props(flash,relative_location=V(-39.,0.,0.),relative_scale3d=V(3.,1.,1.),hidden_in_game=True,cast_hidden_shadow=False)
        defaults(b,p)
    configure()
    live=eq(sattr('Phase'),me('SequenceID'));done=gt(sattr('Phase'),me('SequenceID'))
    pulse=me('PulseAge')
    init=ev('self.ReceiveBeginPlay',*routequery(),
        tint('Transfer',vector(.016,.864,.552)),visible('Transfer',False),
        user('SetActorEnableCollision',False),put('PulseAge',8.),put('Age',0.))
    tick=ev('self.ReceiveTick',iff(isvalid(me('RouteNode')),iff(inv(sattr('Paused')),[
        increment('Age','DeltaSeconds'),increment('PulseAge','DeltaSeconds'),
        iff(both(done,inv(me('Linked'))),[put('Linked',True),put('PulseAge',0.)]),
        put('Ping',clamp(div(pulse,.723))),
        bind('glow',plus(3.35,mul(.706,m('Sin',mul(4.46,me('Age')))),mul(sattr('LockClock'),5.1))),
        tint('Dish',cvec(live,vector(.017,.81,1.),cvec(done,vector(.012,.997,.418),vector(1.,.298,.048)))),
        mat('Dish','Power',choose(live,'glow',choose(done,plus(1.88,mul(6.,minus(1.,me('Ping')))),.228))),
        visible('Transfer',lt(pulse,.723)),
        iff(lt(pulse,.723),[
            bind('radius',mix(28.,207.,me('Ping'))),
            component('Transfer','SetWorldScale3D',vector(1.48,'radius','radius')),
            mat('Transfer','Power',mix(5.,0.,me('Ping')))
        ])
    ])))
    s=graph(b,form([init,tick]));configure();save(b)
    return dict(path=LINK,size=len(s))

