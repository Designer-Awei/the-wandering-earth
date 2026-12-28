"""Paint close contacts on the visor. Every transient reads the damage clock on the pawn."""
from ps_hud import *
T=read(B/'Art/Flight/Response.json')
F=GAME+'/T_PS_Response'
P=pilot
def print0(k,x,y,w,h,tint,angle=0.):
    return user('DrawTexture',ref(F),x,y,w,h,*T[k]['uv'],tint,q('BLEND_Translucent'),1.,False,angle,m('MakeVector2D',.5,.5))
def symbol(k,x,y,z=1.,tint=None,angle=0.):
    a,b=T[k]['wh']
    return print0(k,addx(x,mul(z,-a*.5)),addy(y,mul(z,-b*.5)),sc(mul(z,float(a))),sc(mul(z,float(b))),tint or color(1.,1.,1.,1.),angle)
def caption():
    cues=read(B/'SoundLab/Cockpit/Safety.json')['subtitles']
    def window(a,b):
        t=P('VoiceAge')
        return clamp(least(div(minus(t,a),.087),div(minus(b,t),.112)))
    return [iff(both(ge(P('VoiceAge'),a),lt(P('VoiceAge'),b)),
            symbol('Road'+str(i),mid(),'captionY',1.,color(1.,1.,1.,window(a,b))))for i,(a,b,_)in enumerate(cues)]
def shield():
    from glass_kit import stamp
    t=P('WoundAge')
    def wash(r,g,b,a):
        return print0('ImpactHalo',0.,0.,W,H,color(r,g,b,a))
    return [
        iff(both(gt(P('Dings'),0),lt(t,.87)),[
            bind('burst',clamp(mul(15.,minus(.096,t)))),
            bind('heat',clamp(div(minus(.53,t),.524))),
            bind('edge',clamp(div(minus(.86,t),.468))),
            bind('amount',P('ImpactAmount')),
            bind('power',mix(.65,1.,'amount')),
            iff(gt('heat',.0),wash(.74,.032,.012,mul('heat','heat','power',.288))),
            iff(gt('burst',.0),wash(1.,.609,.365,mul('burst','power',.101))),
            iff(P('ImpactLocated'),[
                # In zero gravity, preserve the dihedral of the view at the time of impact.
                bind('angle',P('ImpactBearing')),
                bind('size',plus(mix(1.019,.874,'heat'),mul(.113,'burst'))),
                stamp('Bearing',mid(),midy(),'size',color(1.,plus(.065,mul(.31,'burst')),.035,'edge'),'angle')])]),
        iff(both(lt(P('Life'),29.),inv(P('Downed'))),[
            bind('fragile',clamp(div(minus(31.,P('Life')),19.))),
            bind('pulse',plus(.253,mul(.119,m('Cos',mul(6.96,P('OpTime')))))),
            wash(.324,.012,.004,mul('fragile','pulse'))])]
# No second cyan focus ring. The centre bead changes tone in SightMarks.
