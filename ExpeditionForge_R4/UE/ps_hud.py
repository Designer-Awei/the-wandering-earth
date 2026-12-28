"""Screen-space controls and a live debug skeleton. Drawn directly by an AHUD Blueprint."""
from actions import *
from ps_models import tex
D=B/'Art/Visor';TABLE=read(D/'layout.json');TEX=GAME+'/T_PS_Console'
W=me('Across');H=me('Down');S=me('UiRatio')
White=color(.883,.951,1.,1.);Blue=color(.165,.887,1.,1.);Amber=color(1.,.437,.071,1.);BG=color(.006,.012,.018,.85);Mint=color(.29,1.,.53,1.)
def pilot(k):return call(HERO+'.'+k,'pilot')
def start():return bind('pilot',cast(HERO,user('GetOwningPawn')))
def pilotfn(k,*rows):return fn(k,start(),*rows)
def sc(a):return mul(S,a)
def pos(n,which):
    if isinstance(n,str):return n
    if n<0:return minus(which,sc(float(-n)))
    return sc(float(n))
def xx(n):return pos(n,W)
def yy(n):return pos(n,H)
def mid(x=0.,w=W):return plus(mul(w,.5),sc(x))
def midy(x=0.):return mid(x,H)
def addx(n,x):return plus(xx(n),sc(x))
def addy(n,y):return plus(yy(n),sc(y))
def draw(k,x,y,scale=1.,tint=White,uv=None,w=None,h=None):
    d=TABLE[k];a,b=d['wh'];rect=uv or d['uv']
    return user('DrawTexture',ref(TEX),xx(x),yy(y),sc((w or a)*scale),sc((h or b)*scale),*rect,tint,q('BLEND_Translucent'),1.,False,0.)
def number(n,x,y,cnt=2,scale=1.,shade=White):
    out=[]
    xs,ys,us,vs=TABLE['digits']['uv'];us*=.1
    for i in range(cnt):
        d=10.**(cnt-i-1)
        index=m('Percent_IntInt',m('FTrunc',div(n,d)),10)
        off=plus(xs,mul(m('Conv_IntToDouble',index),us))
        out.append(draw('digits',addx(x,i*26.*scale),y,scale,shade,[off,ys,us,vs],37.,52.))
    return out
def fInt(k):return m('Conv_IntToDouble',pilot(k))
def box(x,y,w,h,col):return user('DrawRect',col,xx(x),yy(y),sc(w),sc(h))
def line(x,y,u,v,c,w):return user('DrawLine',xx(x),yy(y),xx(u),yy(v),c,sc(w))
def ctx():
    return pilotfn('Header',
        draw('logo',39,32),iff(pilot('InTrial'),draw('Trial',114.,68.),draw('Free',114.,68.)),
        draw('score',-307.,32.),
        *number(least(fInt('TotalHits'),999.),-245.,46.,3,.72,Blue),*number(least(fInt('TotalPulses'),999.),-141.,46.,3,.72),
        iff(pilot('IsSlow'),draw('slow',39,111)),
        iff(pilot('DrawRig'),draw('skeleton',39,155.)),
        iff(pilot('FreezePose'),draw('frozen',mid(-153.),104.)),
        iff(pilot('InTrial'),[draw('clock',mid(-82.),36.),*number(m('Conv_IntToDouble',m('FCeil',pilot('TimeLeft'))),mid(-25.),44.,2,.69,Amber)]),
        iff(pilot('HasResult'),[draw('end',mid(-240.),116.),*number(fInt('PreviousResult'),mid(-218.),195.,3,.66,Blue),*number(fInt('LastStreak'),mid(-68.),195.,3,.66),*number(fInt('PersonalBest'),mid(82.),195.,3,.66,Amber)]))
def equipment():
    label=iff(pilot('Reloading'),draw('reload',-130.,-175.),iff(pilot('Changing'),draw('change',-130.,-175.),iff(gt(pilot('PulseAge'),.14),iff(pilot('HoldAim'),draw('aim',-130.,-175.)),draw('pulse',-130.,-175.))))
    return pilotfn('ChargeDisplay',
        iff(pilot('IsIon'),draw('ion',-321.,-133.),draw('lux',-321.,-133.)),
        *number(fInt('ActiveCharge'),-195.,-124.,2,1.13),*number(fInt('Capacity'),-98.,-108.,2,.597,White),
        bind('width',mul(pilot('CellRatio'),239.)),
        iff(pilot('IsIon'),box(-301.,-61.,'width',5.,Amber),box(-301.,-61.,'width',5.,Blue)),
        label,
        iff(either(pilot('Reloading'),pilot('Changing')),[
            box(mid(-72.),midy(55.),144.,4.,BG),
            box(mid(-72.),midy(55.),mul(144.,choose(pilot('Reloading'),pilot('ExtractPhase'),pilot('EquipPhase'))),4.,Amber)]))
def posture():
    def state(v):return draw(v,58.,-73.)
    alive=iff(pilot('IsAirborne'),state('jump'),
        iff(lt(pilot('LandingAge'),.21),state('land'),
        iff(pilot('GroundedLow'),state('crouch'),
        iff(gt(pilot('PlanarSpeed'),230.),state('run'),
        iff(gt(pilot('PlanarSpeed'),8.),state('walk'),state('still'))))))
    return pilotfn('Stance',
        draw('pilot',39.,-115.),alive,
        iff(pilot('ThirdPerson'),[draw('tp',58.,-109.),
            iff(pilot('OrbitActive'),draw('turn',183.,-108.),iff(pilot('ShoulderFlip'),draw('flip',183.,-108.),draw('right',183.,-108.)))],
            draw('fp',58.,-109.)),
        *number(div(pilot('PlanarSpeed'),100.),122.,-76.,1,.57),
 
        *number(div(pilot('PlanarSpeed'),10.),142.,-76.,1,.57),
        draw('starter',39.,-166.,.92),
        iff(pilot('HintsHidden'),draw('help',mid(-250.),midy(-299.5))))
def aim():
    from field_display import reticle
    return reticle()
def screen():
    from glass_director import paint,clear
    from storyhud import transitions,rig_visible
    looking=both(pilot('PhotoKey'),eq(pilot('Chapter'),4),eq(pilot('Checkpoint'),7),pilot('Rescued'),pilot('EvacClear'),inv(pilot('PhotoLocked')),inv(pilot('PhotoBusy')),inv(pilot('InBriefing')),inv(pilot('FreezePose')))
    film=both(pilot('InCut'),pilot('AfterlightActive'),inv(pilot('InBriefing')))
    normal=[iff(film,user('AfterlightReadout'),iff(either(inv(pilot('CleanView')),pilot('InStory'),pilot('Delivered'),pilot('Downed')),paint())),
            iff(both(pilot('DrawRig'),inv(both(pilot('InGallery'),pilot('HintsHidden'))),rig_visible()),user('Joints')),transitions()]
    return ev('self.ReceiveDrawHUD',start(),
        iff(sysop('IsValid','pilot'),[
            put('Across',m('Conv_IntToDouble','SizeX')),put('Down',m('Conv_IntToDouble','SizeY')),
            put('UiRatio',least(div(W,1600.),div(H,900.))),
            iff(either(pilot('ShutterFrame'),pilot('PostcardOpen'),looking,film,pilot('CleanView')),clear()),
            iff(inv(pilot('ShutterFrame')),iff(pilot('PostcardOpen'),user('ViewPostcard'),iff(looking,user('ThroughLens'),normal)))]))
def run():
    from field_hud import assets
    from glass_director import functions0 as allcards
    import glass_kit
    if ARG in ('battery','bscode'):
        tex('T_PS_Battery',B/'Apogee/Optics','ui',GAME,ARG=='battery')
    elif ARG=='transit':
        tex('T_PS_Transit',D,'ui',GAME,True)
    else:assets()
    # Shared controls texture is supplied by the HUD atlas build.
    a=tex('T_PS_Console',D,'ui',GAME,ARG not in ('logic','skip','transit','battery','bscode'))
    from ps_models import MAT
    if ARG not in ('transit','battery','bscode'):save(props(load(MAT+'/T_PS_Marks'),never_stream=True))
    p={'SelectedSkin':(BL.get_object_reference_type(u.SkeletalMeshComponent),None,'Diagnostics')};vars0(p,'Across Down UiRatio','Design scale')
    import rv_marks
    rv_marks.declare(p)
    import bs_hud
    bs_hud.bindvars(p)
    glass_kit.declare(p)
    funcs=[ctx(),equipment(),posture(),aim(),*allcards()]
    if ARG=='simple':funcs.append(fn('Joints',put('Down',H)))
    else:
        from joints import skeleton
        funcs.extend(skeleton())
    names=[f.split('`')[1]for f in funcs]
    bp=setupbp(HUD,u.HUD,p,names)
    # Only retire the prior generated HUD graphs. Unknown designer functions
    # stay under the compiler's strict upsert protection.
    prior=('Affiliations Azimuth BatterySight Beacon BreachReadout CabinReadout CapitalMeter CargoIFF '
        'ChargeDisplay CountEscorts CrewReadout Cue Emplacement EngineReadout FriendMark GarageReadout '
        'GateCard GunApproach GunMeter Header Health HostileMark InterceptReadout LocateBlue LocateRed '
        'LockMargins MarkBlueSuit MarkRedSuit ModuleReadout OptionalBeacon PaintHostile ParkAssist '
        'PrimaryBeacon RoadReadout SaveBearing ScreenLens ShipboardIFF SiteGear SiteLabel SiteMotion '
        'Stance StationReadout SuitReadout Task TrackEarth TrackMagazine TruckReadout VacuumIFF VelocityCue VelocityCues PracticeGlass').split()
    retire=[fn(n,':!delete') for n in prior if n not in names and BL.find_graph(bp,n)]
    result=graph(bp,form(funcs+[screen()]+retire))
    defaults(bp,p);save(bp)
    from ps_stage import mode
    if ARG not in ('transit','battery','bscode'):mode()
    return dict(atlas=a.get_path_name(),functions=names,path=HUD,size=len(result))

