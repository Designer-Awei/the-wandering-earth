"""SH full-body presentation, camera-safe shadows and reversible hands-free locomotion.
The story owns QuietZone. This module is the only writer of the current Stowed fraction.
"""
from actions import *
SECONDS=.52
STOW_POINT=.52
READY=.08
def install(bp,body):
    # The source pilot has a detached helmet. Match the head, vest and active equipment
    # to the hidden full body. Camera-scaled sleeves and props never produce a shadow.
    props(body,cast_shadow=True,cast_dynamic_shadow=True,cast_hidden_shadow=True)
    for k in ('Comms','Harness','FlightPack','Pack','Core'):
        c=sub(bp,k,u.StaticMeshComponent)
        props(c,cast_shadow=True,cast_dynamic_shadow=True,cast_hidden_shadow=k in ('Comms','Harness'))
    for k in ('Sleeves','Emitter','Cartridge'):
        c=sub(bp,k,u.SkeletalMeshComponent,'Sight') if k=='Sleeves' else sub(bp,k,u.StaticMeshComponent)
        props(c,cast_shadow=False,cast_dynamic_shadow=False,cast_hidden_shadow=False)
def armed():
    return both(inv(me('QuietZone')),le(me('Stowed'),READY))
def freepose():
    def smooth(k):return mul(k,k,minus(3.,mul(2.,k)))
    def arc(x):return mul(4.,x,minus(1.,x))
    def u0(a,b):return clamp(div(minus(me('Stowed'),a),b-a))
    return fn('HandsAtRest',
        iff(inv(either(me('FreezePose'),me('InBriefing'))),sm('Stowed',select(me('QuietZone')),1./SECONDS,True)),
        bind('park',u0(READY,.286)),bind('release',u0(.319,.979)),
        put('ParkPhase',least(.444,mul(me('Stowed'),.88))),
        put('ParkLayer',smooth('park')),put('FreeHands',smooth('release')),
        put('ParkAssist',mul(me('ParkLayer'),minus(1.,me('Compact')))),
        # Exact motion samples clear the suit at rest. Mixed knee and shoulder arcs
        # need extra space during a reversal, a landing, a crouch or a sideways lean.
        bind('knee',plus(mul(1.95,arc(me('LowAlpha'))),mul(1.60,me('LowAlpha'),arc(me('TravelAlpha'))),mul(1.48,arc(me('RunAlpha'))))),
        bind('airgap',mul(2.85,peak(arc(me('Air')),arc(me('Landing'))))),
        bind('bias',plus(peak('knee','airgap'),mul(.93,me('TravelAlpha')),mul(.248,ab(me('BodyPitch'))),mul(.50,me('TravelAlpha'),me('LateralAlpha')))),
        bind('sweep',arc(me('FreeHands'))),
        put('ClearL',least(9.,plus('bias',mul(.816,peak(0.,minus(0.,me('BodyRoll')))),mul(mix(4.27,9.95,me('Compact')),'sweep')))),
        put('ClearR',minus(0.,least(9.,plus('bias',mul(.816,peak(0.,me('BodyRoll'))),mul(1.48,'sweep'))))))
def representation():
    # Cast hidden shadows only in the local first-person view. In third person these
    # exact same primitives render normally. A cinematic or gallery camera leaves no
    # detached helmet, backpack or equipment shadow behind when the actor is hidden.
    active=inv(either(me('ObserverCamera'),me('ShowCameras')))
    full=both(me('ThirdPerson'),inv(me('CameraClose')))
    world=[('Mesh',True),('Comms',True),('Harness',True),
            ('FlightPack',both(me('InSpace'),ne(me('SiteId'),2))),('Pack','held'),('Core','held')]
    settings=[]
    for k,on in world:
        draw='exterior' if on is True else both('exterior',on)
        cast0='interior' if on is True else both('interior',on)
        settings.extend((visible(k,draw),call('PrimitiveComponent.SetCastHiddenShadow',me(k),cast0)))
    return fn('SuitProjection',
        bind('exterior',both(active,full)),bind('interior',both(active,inv(full))),
        bind('held',lt(me('Stowed'),STOW_POINT)),*settings,
        visible('Sleeves',both('interior',lt(me('Stowed'),.958))),
        visible('Emitter',both('interior','held')),visible('Cartridge',both('interior','held')))
def initial():
    # Execute directly after StartChapter or a checkpoint restore that sets QuietZone.
    return [put('Stowed',select(me('QuietZone'))),put('Compact',select(me('IsIon'))),
            user('HandsAtRest'),user('PilotPose'),user('GlovePose'),user('SuitProjection')]
