"""Per-session picture settings, preserving native-size HUD composition.
Changes apply to a running game. Never modify editor play settings or other projects.
"""
from sector import *
from ps_confbox import DISPLAY
def declare(p):
    cat='25   Display'
    p['DisplayConfig']=(sceneclass(DISPLAY),None,cat)
    vars0(p,'PictureMode ImageScale TemporalScale DisplayWidth DisplayHeight',cat,INT,0)
    vars0(p,'WindowAge',cat)
    vars0(p,'AllowDisplay HeldProfile',cat,FLAG,False)
def command(k,value):
    return sysop('ExecuteConsoleCommand',call('KismetStringLibrary.BuildString_Int',q(k+' '),q(''),value,q('')),pc())
def apply():
    target=me('PictureMode')
    auto=eq(target,0);native=eq(target,1)
    cap=choose(auto,2073600.,1440000.)
    def snap(x):return m('FTrunc',plus(x,.5))
    return fn('DisplayScale',
        bind('(winX winY)',call('PlayerController.GetViewportSize',pc())),
        put('WindowAge',.53125),
        iff(both(gt('winX',64),gt('winY',64),either(ne('winX',me('DisplayWidth')),ne('winY',me('DisplayHeight')))),[
            put('DisplayWidth','winX'),put('DisplayHeight','winY'),
            bind('pixels',mul(m('Conv_IntToDouble','winX'),m('Conv_IntToDouble','winY'))),
            bind('ratio',choose(native,1.,clamp(m('Sqrt',div(cap,peak(1.,'pixels'))),.22,1.))),
            # Use temporal reconstruction up to 4/3 followed by a spatial resolve, so the
            # temporal pass itself does not pay the cost of a full UHD frame.
            bind('primary',choose(auto,peak(.75,'ratio'),1.)),
            put('ImageScale',snap(mul(100.,div('ratio','primary')))),
            put('TemporalScale',snap(mul(100.,'primary'))),
            command('r.SecondaryScreenPercentage.GameViewport',me('ImageScale')),
            command('r.ScreenPercentage',me('TemporalScale'))
        ]))
def start():
    return fn('ScreenPolicy',
        bind('sceneName',g('GetCurrentLevelName',False)),
        put('DisplayConfig',cast(DISPLAY,g('GetGameInstance'))),
        put('AllowDisplay',both(isvalid(me('DisplayConfig')),inv(call('KismetStringLibrary.Contains','sceneName',q('PIE_'),False,False)),
            inv(sysop('ParseParam',sysop('GetCommandLine'),q('PSCustomDisplay'))))),
        iff(me('AllowDisplay'),[
            put('PictureMode',call(DISPLAY+'.GraphicsChoice',me('DisplayConfig'))),user('DisplayScale')]))
def tick():
    return fn('ReviewPicture',
        iff(both(me('InBriefing'),tap('N'),inv(me('HeldProfile'))),[
            put('PictureMode',m('Percent_IntInt',plus(me('PictureMode'),1),3)),
            seton(DISPLAY,me('DisplayConfig'),'GraphicsChoice',me('PictureMode')),
            put('DisplayWidth',0),put('WindowAge',0.),play('Seat',.221,1.368)]),
        put('HeldProfile',pressed('N')),put('WindowAge',minus(me('WindowAge'),me('StepSeconds'))),
        iff(le(me('WindowAge'),0.),user('DisplayScale')))
def funcs():return [start(),tick(),apply()]
