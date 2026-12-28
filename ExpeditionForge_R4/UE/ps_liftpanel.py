"""A single passenger cue, derived from the actual latch, seat and release states."""
from ps_lift import *
from ps_models import tex
folder=BASE+'/B4/Gameplay/LFT'
NAME0='T_PS_Lift'
art=B/'Art/Lift'
I=json.loads((art/'Cabin.json').read_text(encoding='utf8'))
A=folder+'/'+NAME0
def arg(k):return call(TRAVELLER+'.'+k,'passenger')
ss=arg('RideStage');seconds=arg('FlightTime')
def scaled(v):return mul('scaleUI',v)
def gap(w):return mul(minus('screenW',scaled(w)),.5)
def vertical(h):return mul(minus('screenH',scaled(h)),.5)
def sprite(k,x,y,z=1.,strength=1.):
    if k=='manual':
        sub=read(B/'Art/Flight/folio.json')['Ascent']
        d=dict(w=sub['wh'][0],h=sub['wh'][1],uv=sub['uv'])
        asset=GAME+'/T_PS_Folio'
    else:
        d=I[k];asset=A
    def value(c):return scaled(float(c))if isinstance(c,(float,int))else c
    if x=='center':x=gap(d['w']*z)
    if y=='center':y=vertical(d['h']*z)
    return user('DrawTexture',ref(asset),value(x),value(y),scaled(d['w']*z),scaled(d['h']*z),*d['uv'],color(1.,1.,1.,strength),q('BLEND_Translucent'),1.,False,0.)
def center(k,y,z=1.):return sprite(k,'center',minus('screenH',scaled(y)),z)
def window(key,x,y,z=1.):
    d=read(B/'Art/Flight/Field.json')[key]
    width=scaled(d['wh'][0]*z);height=scaled(d['wh'][1]*z)
    if x=='centre':x=mul('screenW',.5)
    return user('DrawTexture',ref(GAME+'/T_PS_Field'),minus(x,mul(width,.5)),minus(y,mul(height,.5)),
        width,height,*d['uv'],color(1.,1.,1.,1.),q('BLEND_Translucent'),1.,False,0.)
def normal():
    foot=minus('screenH',scaled(157.))
    def do(k):return window(k,'centre',foot,1.025)
    from wayfinding import compass
    # Both directions use the same locator as the pilot. The arrival marker is
    # bound to the real handoff volume even if the crew moves it in the editor.
    seat=plus(eye_point(arg('Gimbal')),vector(0.,-5.1,7.))
    brief=both(eq(ss,0),arg('Reachable'),arg('B4UseReady'))
    inside=both(eq(ss,7),arg('B4Inside'))
    approaching=both(eq(ss,7),inv(arg('B4Retry')),inv(arg('B4Inside')))
    goal=m('SelectVector',seat,call('SceneComponent.K2_GetComponentLocation',arg('B4Gate')),eq(ss,0))
    return [
        iff(both(either(eq(ss,0),approaching),isvalid(arg('B4Gate'))),[
            bind('cabCam',g('GetPlayerCameraManager',0)),
            bind('cabEye',call('PlayerCameraManager.GetCameraLocation','cabCam')),
            bind('cabFrame',call('PlayerCameraManager.GetCameraRotation','cabCam')),
            *compass(goal,actorpos('passenger'),'cabEye','cabFrame','screenW','screenH','scaleUI',
                     eq(ss,0),solo=('OutboundSeat','Airbridge'),
                     # Leave the painted B5 hand-off plate unobstructed.
                     label_height=choose(eq(ss,7),-69.,0.)),
            iff(both(brief,'pinScene'),window('Seat',clamp('pinX',scaled(112.),minus('screenW',scaled(112.))),plus('pinY',scaled(42.)),1.))]),
        # The actual buckle and tensioning animation are the progress indicator.
        iff(both(eq(ss,2),arg('PullReady'),inv(arg('Tighten')),lt(arg('Harness'),.997)),do('Tie')),
        iff(both(eq(ss,3),eq(arg('Prompt'),4),inv(arg('FacingOut')),inv(arg('AskedWindow'))),do('Look')),
        iff(both(eq(ss,5),ge(arg('ArrivalDoor'),.9999),arg('B4UseReady')),do('Release')),
        iff(both(inside,inv(arg('B4Retry')),inv(arg('B4Ticket'))),center('cue2',151.))]
def manual():
    return [user('DrawRect',color(.002,.008,.014,.398),0.,0.,'screenW','screenH'),
        sprite('manual','center','center',1.11),
        bind('cardY',plus(vertical(0.),scaled(315.))),
        bind('leftX',choose(arg('AllowDisplay'),minus(mul('screenW',.5),scaled(224.)),gap(I['cue8']['w']))),
        iff(arg('B4Ticket'),sprite('cue8','leftX','cardY'),sprite('cue9','leftX','cardY')),
        iff(arg('AllowDisplay'),[
            iff(eq(arg('PictureMode'),i),sprite('cue'+str(10+i),plus(mul('screenW',.5),scaled(57.)),'cardY'))for i in range(3)])]
def hud():
    return ev('self.ReceiveDrawHUD',
        bind('screenW',m('Conv_IntToDouble','SizeX')),bind('screenH',m('Conv_IntToDouble','SizeY')),
        bind('scaleUI',least(div('screenW',1600.),div('screenH',900.))),
        bind('passenger',cast(TRAVELLER,g('GetPlayerPawn',0))),
        iff(isvalid('passenger'),[
            iff(arg('B4Paused'),manual(),iff(inv(arg('B4Leaving')),[
                iff(arg('B4Linked'),[
                    iff(inv(arg('B4MuteHUD')),normal()),
                    iff(arg('B4Retry'),center('cue3',224.),
                        iff(gt(arg('B4Warning'),0.),center('cue4',224.)))
                ],sprite('cue5','center','center',1.15))
            ]))]))
def run():
    assert E==W/'PolarShift_R4'
    if ARG=='sheet':
        # No graph edits. All normalized UVs of the live table must be stable.
        import json
        prior=B/'LiftIntake/Rollback/Cabin03/ExpeditionForge_R4/Art/Lift/Cabin.json'
        assert json.loads(prior.read_text('utf-8-sig'))==I
        sheet=tex(NAME0,art,'ui',folder,True)
        return dict(hud=PANEL,sheet=sheet.get_path_name(),cards=len(I),unchangedUV=True)
    b=load(PANEL,u.Blueprint)
    sheet=load(A,u.Texture2D)if ARG in ('logic','glass') else tex(NAME0,art,'ui',folder,True)
    out=compile_part(b,[hud()])
    assert 'T_PS_Field'in out and 'T_LFT_Seat_HUD' not in out and NAME0 in out
    save(b)
    return dict(hud=PANEL,sheet=sheet.get_path_name(),cards=len(I),logic=len(out))

