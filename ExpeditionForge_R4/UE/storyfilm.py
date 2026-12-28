"""Afterlight, reel 72. On failure release the decoder and restore the original realtime take."""
from story import *
BANK=BASE+'/Cinematics'
MOVIE=BANK+'/FMS_PS_Afterlight'
PLAYER=BANK+'/MP_PS_Afterlight'
SOUND=BANK+'/S_PS_Afterlight'
FRAME=BANK+'/MT_PS_Afterlight'
PRODUCT=me('AfterlightPlayer')
PENDING=me('AfterlightActive')
RUNNING=me('AfterlightRunning')
CLOCK=me('AfterlightPosition')
STALL=me('AfterlightStall')
AGE=me('AfterlightAge')
PREVIEW=me('AfterlightPreview')
DURATION=54.
def media(op,*args):return call('MediaPlayer.'+op,PRODUCT,*args)
def properties(p):
    group='24   Departure'
    p['AfterlightPlayer']=(BL.get_object_reference_type(u.MediaPlayer),load(PLAYER,u.MediaPlayer),group)
    p['AfterlightSource']=(BL.get_object_reference_type(u.FileMediaSource),load(MOVIE,u.FileMediaSource),group)
    vars0(p,'AfterlightActive AfterlightPreview AfterlightRunning AfterlightPaused AfterlightRestore AfterlightBackup',group,FLAG,False)
    vars0(p,'AfterlightPosition AfterlightAge AfterlightStall',group)
def launch():
    ok=both(sysop('IsValid',PRODUCT),sysop('IsValid',me('AfterlightSource')))
    return [put('AfterlightAge',0.),put('AfterlightPosition',0.),put('AfterlightStall',0.),
        put('AfterlightPaused',False),put('AfterlightRunning',False),put('AfterlightBackup',False),
        iff(ok,put('AfterlightActive',media('OpenSource',me('AfterlightSource')))),
        iff(inv(PENDING),user('FallbackDeparture'))]
def release():
    return fn('ReleaseDeparture',
        iff(me('AfterlightRestore'),[g('SetEnableWorldRendering',True),put('AfterlightRestore',False)]),
        iff(PENDING,[put('AfterlightActive',False),iff(sysop('IsValid',PRODUCT),media('Close'))]),
        put('AfterlightPaused',False),put('AfterlightRunning',False))
def fallback():
    return fn('FallbackDeparture',
        user('ReleaseDeparture'),put('AfterlightBackup',True),
        call('AudioComponent.Stop',me('TrackAudio')),put('PlayingReel',0),
        put('CutAge',0.),put('CutLength',16.4))
def watch():
    # Running time comes from the decoder. A stalled or missing stream never blocks the save.
    return fn('ScreenDeparture',
        increment('AfterlightAge',D),
        iff(media('IsPlaying'),[
            put('AfterlightPosition',m('GetTotalSeconds',media('GetTime'))),
            iff(inv(RUNNING),[
                put('AfterlightRunning',True),
                iff(g('GetEnableWorldRendering'),[
                    put('AfterlightRestore',True),g('SetEnableWorldRendering',False)])]),
            iff(gt(CLOCK,plus(T,.000001)),[put('CutAge',least(CLOCK,DURATION)),put('AfterlightStall',0.)],
                increment('AfterlightStall',D))],
            increment('AfterlightStall',D)),
        # The media clock follows presentation. Do not cap playback with the independent simulation clock.
        iff(both(ge(T,DURATION-.72),either(inv(media('IsPlaying')),gt(STALL,.289))),put('CutAge',DURATION),
            iff(either(media('HasError'),gt(STALL,2.6)),user('FallbackDeparture'))))
def tick():
    stopped=either(PAUSED,me('ShowCameras'))
    return iff(PENDING,iff(either(WAIT,inv(CUT),ne(K,72)),user('ReleaseDeparture'),
        iff(ne(stopped,me('AfterlightPaused')),[
            put('AfterlightPaused',stopped),
            iff(stopped,media('Pause'),media('Play'))])))
def funcs():return [release(),fallback(),watch()]
def end():return ev('self.ReceiveEndPlay',iff(PENDING,user('ReleaseDeparture')))
def preview():
    # The optional QA entrance never writes the user's journey (nor the QA completion slot).
    import storycore
    return [put('AfterlightPreview',both(me('TestVisit'),sysop('ParseParam',sysop('GetCommandLine'),q('PSAfterlight')))),
        iff(PREVIEW,[put('HasBurn',True),setattr0('Ignited',True),setattr0('CoreTemp',1.),*step(2,False),*storycore.finale()])]
