"""The home photograph, an optional in-world memento at the return collar.
The viewport file name is generated locally. No path is accepted from input.
"""
from story import *
from ps_models import MAT
PLATE=MAT+'/M_PS_Postcard'
SLOT='ReturnDisplay'
def declare(p):
    cat='24   Postcard'
    vars0(p,'ShutterFrame PhotoKey PhotoBusy PhotoLocked PhotoSteady PostcardOpen PrintsHere PhotoSaving','24   Postcard',FLAG,False)
    vars0(p,'FrameHold ShutterAge PhotoNotice Stowed PeaceTime PlateRatio','24   Postcard')
    p['PhotoResult']=(INT,0,cat)
    p['PhotoFile']=('string',None,cat)
    p['Postcard']=(BL.get_object_reference_type(u.Texture2D),None,cat)
    p['LastLens']=(ROT,None,cat)
def install(bp):
    c=sub(bp,SLOT,u.StaticMeshComponent)
    nocollide(c)
    c.set_static_mesh(load('/Engine/BasicShapes/Plane',u.StaticMesh))
    c.set_material(0,load(PLATE))
    props(c,cast_shadow=False,hidden_in_game=True,receives_decals=False,can_ever_affect_navigation=False)
def concat(a,b):return call('KismetStringLibrary.Concat_StrStr',a,b)
def notice(i,d):return [put('PhotoResult',i),put('PhotoNotice',d)]
def snap():
    return fn('Photograph',
        bind('identifier',call('KismetGuidLibrary.NewGuid')),
        put('PhotoFile',concat(concat(q('Expedition_'),call('KismetGuidLibrary.Conv_GuidToString','identifier')),q('.png'))),
        put('ShutterFrame',True),put('PhotoBusy',True),put('PhotoLocked',True),put('ShutterAge',0.),
        put('FrameHold',0.),put('PhotoNotice',0.),put('PostcardOpen',False),
        sysop('ExecuteConsoleCommand',concat(q('Shot -nosuffix filename='),me('PhotoFile')),pc()),play('Seat',.278,1.22))
def lightbox():
    return fn('Lightbox',
        put('PhotoBusy',False),put('PhotoSaving',False),
        bind('path',concat(call('BlueprintPathsLibrary.ScreenShotDir'),me('PhotoFile'))),
        bind('texture',call('KismetRenderingLibrary.ImportFileAsTexture2D','path')),
        iff(isvalid('texture'),[
            put('Postcard','texture'),put('PhotoMade',True),
            bind('pw',m('Conv_IntToDouble',call('Texture2D.Blueprint_GetSizeX','texture'))),
            bind('ph',m('Conv_IntToDouble',call('Texture2D.Blueprint_GetSizeY','texture'))),
            put('PlateRatio',div('pw',peak(1.,'ph'))),
            bind('plate',call('PrimitiveComponent.CreateDynamicMaterialInstance',me(SLOT),0,ref(PLATE),q('Home'))),
            iff(isvalid('plate'),[
                call('MaterialInstanceDynamic.SetTextureParameterValue','plate',q('Photograph'),'texture'),
                component(SLOT,'SetAbsolute',True,True,True),
                at(SLOT,vector(-2611.,260.,209.),rot(0.,-90.,90.),True),
                component(SLOT,'SetWorldScale3D',vector(least(1.736,mul(1.014,me('PlateRatio'))),least(1.014,div(1.736,peak(.01,me('PlateRatio')))),1.)),
                visible(SLOT,True),put('PrintsHere',True)]),
            *notice(2,3.08),play('Clear',.238,1.341)
        ],notice(3,2.573)))
def waitforfile():
    return fn('Darkroom',
        increment('ShutterAge',D),
        iff(ge(me('ShutterAge'),.123),[
            bind('full',concat(call('BlueprintPathsLibrary.ScreenShotDir'),me('PhotoFile'))),
            iff(call('BlueprintPathsLibrary.FileExists','full'),
                iff(me('PhotoSaving'),user('Lightbox'),put('PhotoSaving',True)),
                iff(gt(me('ShutterAge'),2.56),[put('PhotoBusy',False),put('PhotoSaving',False),*notice(3,2.561)]))]))
def meter():
    # Framing is a free choice. Translation AND angular speed must settle.
    # A missed exposure leaves the previous photograph intact.
    notready=either(PAUSED,WAIT,CUT,me('ObserverCamera'))
    return fn('ExposureMeter',
        put('ShutterFrame',False),
        iff(me('PhotoBusy'),user('Darkroom')),
        put('PhotoKey',pressed('K')),
        iff(inv(me('PhotoKey')),put('PhotoLocked',False)),
        put('PostcardOpen',both(pressed('J'),isvalid(me('Postcard')),inv(notready),inv(me('PhotoKey')))),
        iff(inv(PAUSED),put('PhotoNotice',peak(0.,minus(me('PhotoNotice'),D)))),
        bind('lens',call('SceneComponent.K2_GetComponentRotation',me('Sight'))),
        iff(both(isstep(7),me('Rescued'),me('EvacClear'),me('OutsideHull'),inv(notready),inv(me('PhotoBusy')),inv(me('PhotoLocked'))),[
            bind('(ax ay az)',m('BreakRotator',m('NormalizedDeltaRotator','lens',me('LastLens')))),
            put('PhotoSteady',both(le(me('DriftSpeed'),40.),le(vsize(vector('ax','ay','az')),mul(10.,D)))),
            iff(me('PhotoKey'),[
                put('PhotoNotice',0.),
                iff(me('PhotoSteady'),[
                    increment('FrameHold',least(.066667,D)),
                    iff(ge(me('FrameHold'),.85),user('Photograph'))
                ],put('FrameHold',0.))
            ],iff(gt(me('FrameHold'),0.),[put('FrameHold',0.),*notice(4,1.387)]))
        ],[put('FrameHold',0.),iff(me('PhotoKey'),put('PhotoLocked',True))]),
        put('LastLens','lens'))
def disengage():
    return fn('StowEquipment',
        iff(me('QuietZone'),[
            increment('PeaceTime',D),put('Zoom',0.),put('Changing',False),put('Reloading',False),
            put('IsRepeating',False),put('Exchange',0.),put('Switch',0.)],put('PeaceTime',0.)))
def funcs():return [snap(),lightbox(),waitforfile(),meter(),disengage()]
