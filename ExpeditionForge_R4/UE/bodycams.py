"""Expose UE-native, editable camera tracks. Measured head keys are stored
at 30 Hz. Realtime director shots use the same curves as the 24 Hz renders.
The third curve stores horizontal FOV, focal distance (cm) and f-stop.
"""
from story import *
def asset(clip,what):return BASE+'/Cinematics/CR_PS_'+clip+'_'+what
def take(clip,t=T,delta=None,bank=None):
    def sample(track):return call('CurveVector.GetVectorValue',ref(asset(clip,track)),t)
    head=sample('Head')
    if delta:head=plus(head,delta)
    a,b,c,d,e,f=[clip+k for k in ['Pitch','Yaw','Roll','Fov','Focus','Fstop']]
    return [bind('('+a+' '+b+' '+c+')',m('BreakVector',sample('Rotation'))),
        bind('('+d+' '+e+' '+f+')',m('BreakVector',sample('Lens'))),put('Dolly',head),
        put('Focal',d),put('DollyView',rot(a,b,plus(c,bank)if bank else c))]
def timed(clip,a,b):
    return take(clip,ramp(T,a,b,False))
def cutnow():
    return call('PlayerCameraManager.SetGameCameraCutThisFrame',g('GetPlayerCameraManager',0))
def rim(*moments):
    return iff(either(*(both(lt(minus(T,D),t0),ge(T,t0))for t0 in moments)),cutnow())

