"""Canvas-only sight and belt line. Reads the current pawn once per draw, including the
real cell counter, slide handling, damage and sight-assist clocks. Nothing is timed here.
"""
from glass_kit import *
VISIBLE=both(inv(P('QuietZone')),inv(MOUNT),inv(P('OrbitActive')),inv(P('ObserverCamera')),
             inv(P('PhotoBusy')),inv(P('FreezePose')),le(P('BastionRelease'),0.),
             either(lt(P('Stowed'),.11),P('Reloading'),P('Changing')))
def reticle():
    p,t,k,c=[P(n)for n in ('HitAge','TearAge','DropAge','CutAgeFx')]
    def tinted(shade,a):return color(*shade,a)
    def indicator(key,age,duration,shade):
        pct=clamp(div(age,duration))
        return stamp(key,mid(),midy(),mul('glassScale',mix(1.17,.91,pct)),tinted(shade,minus(1.,mul(pct,pct))))
    hairs=[]
    for side in (-1.,1.):
        hairs.extend([stamp('Hair',mid(mul(side,'offset')),midy(),'glassScale','hairInk'),
                      stamp('Hair',mid(),midy(mul(side,'offset')),'glassScale','hairInk',90.)])
    return pilotfn('SightMarks',
        bind('zoom',clamp(P('Zoom'))),
        bind('glassScale',peak(1.,div(.939,peak(.25,S)))),
        bind('offset',mul('glassScale',plus(10.65,mul('zoom',-4.1),mul(P('TravelAlpha'),2.61),mul(P('RunAlpha'),3.98),
              mul(P('ThrustAlpha'),3.35),mul(P('SoftHeat'),3.),mul(P('SoftKick'),3.93)))),
        bind('hairInk',tinted((.953,.952,.915),mul(1.,minus(1.,clamp(div('zoom',.68))),
                mix(.15,1.,clamp(div(p,.143)))))),
        iff(inv(either(P('Changing'),P('Reloading'),both(P('ThirdPerson'),P('OrbitActive')))),[
            iff(lt('zoom',.68),hairs),
            stamp('Bead',mid(),midy(),mul('glassScale',mix(1.,1.12,'zoom')),
                color(1.,choose(P('SightCoupled'),.69,.967),choose(P('SightCoupled'),.218,.925),1.))]),
        iff(lt(p,.337),[
            branch([(lt(k,.258),indicator('Fall',k,.258,(1.,.368,.118))),
                    (lt(t,.202),indicator('Crack',t,.202,(1.,.791,.371)))],
                iff(lt(p,.133),indicator('Touch',p,.133,(1.,.985,.942)))),
            iff(lt(c,.14),[box(mid(-3.5),midy(-19.5),7.,1.42,
                color(1.,.812,.52,clamp(div(minus(.14,c),.098))))])]))
def digits(value,x,y,z,hue):
    u,v,w,h=INDEX['Figure0']['uv'];step=INDEX['Figure1']['uv'][0]-u
    def wheel(i,x0):
        val=m('Percent_IntInt',m('FTrunc',div(value,i)),10)
        return stamp('Figure0',x0,y,z,hue,uv=[plus(u,mul(step,dec(val))),v,w,h])
    return [iff(ge(value,10.),wheel(10.,addx(x,-8.81*z))),
            wheel(1.,addx(x,choose(ge(value,10.),8.81*z,0.)))]
def counter():
    # A single register in both first and third person prevents the projected
    # LED from sliding off the optic during a quick pan. Capacity, not a fake reserve.
    a=fInt('ActiveCharge');capacity=fInt('Capacity')
    return pilotfn('SightWindow',
        put('GlassShown',False),
        iff(VISIBLE,[
            bind('clip',clamp(a,0.,99.)),bind('maxClip',clamp(capacity,0.,99.)),
            bind('low',le('clip',3.)),bind('dry',le('clip',.1)),
            bind('paper',color(1.,choose('dry',.149,choose('low',.592,.97)),
                choose('dry',.06,choose('low',.173,.891)),1.)),
            bind('y',yy(-61.)),bind('change',P('Changing')),
            bind('working',either(P('Reloading'),'change')),
            bind('taken',choose('change',P('EquipPhase'),P('ExtractPhase'))),
            iff('working',[
                iff('change',stamp('Switching',mid(-57.),'y',.96),stamp('Replacing',mid(-57.),'y',.96)),
                box(mid(-78.),yy(-49.),45.,2.2,color(.005,.006,.007,.8)),
                box(mid(-78.),yy(-49.),mul(45.,clamp('taken')),2.2,color(1.,.72,.29,1.))],
                iff(P('IsIon'),stamp('ModelION',mid(-49.),addy('y',3.)),stamp('ModelLUX',mid(-49.),addy('y',3.)))),
            *digits('clip',mid(-.5),'y',1.,'paper'),
            stamp('ChargeDivider',mid(26.),addy('y',2.),.86),
            *digits('maxClip',mid(45.),addy('y',4.5),.586,color(.806,.81,.78,.98)),
            put('GlassShown',True)]))
def status():
    # Fast white edge, slower rust coloured loss. A pause, camera cut, restart
    # or crossing the threshold erases this last-fraction cue in ReadOpticalState.
    hp=clamp(HP,0.,100.)
    def health():
        return [
            bind('critical',lt(HP,29.)),bind('recent',lt(P('WoundAge'),.52)),
            bind('red',choose('critical',1.,.923)),
            bind('green',choose('critical',.135,choose(lt(HP,53.),.594,.929))),
            bind('blue',choose('critical',.055,choose(lt(HP,53.),.221,.879))),
            bind('chalk',color('red','green','blue',.985)),
            stamp('Shroud',mid(),yy(-51.),1.),
            box(mid(-107.),yy(-37.5),214.,10.,color(.003,.003,.003,.85)),
            box(mid(-105.5),yy(-36.),211.,7.,color(.113,.106,.098,.736)),
            iff('recent',box(mid(-105.5),yy(-36.),mul(2.11,me('GlassDamage')),7.,
                 color(.762,.102,.039,clamp(div(minus(.52,P('WoundAge')),.28))))),
            box(mid(-105.5),yy(-36.),mul(2.11,hp),7.,'chalk'),
            box(mid(-105.5),yy(-36.),mul(2.11,hp),1.,color(1.,1.,1.,.352)),
            stamp('CrossMed',mid(-120.),yy(-32.5),.83,'chalk'),
            iff('critical',stamp('DangerLife',mid(140.),yy(-32.5),.928))]
    return pilotfn('SuitGlass',
        user('Knock'),
        iff(either(both(VISIBLE,inv(P('CleanView'))),both(lt(HP,99.95),either(lt(HP,55.),lt(P('WoundAge'),2.34)))),health()),
        iff(both(P('Exhausted'),inv(P('QuietZone')),lt(ST,19.3)),stamp('Charge',mid(-206.),yy(-61.),.92)))
def mobile():
    return pilotfn('HandControls',
        iff(VISIBLE,[
            user('SightWindow'),
            iff(inv(either(P('Reloading'),P('Changing'))),[
                user('SightMarks'),
                iff(both(inv(UNDER),inv(BUSY),gt(P('ActiveCharge'),0),le(P('ActiveCharge'),2),gt(P('PulseAge'),.94),
                    lt(P('Zoom'),.12),inv(P('Sprinting')),inv(P('HoldPulse')),inv(P('HoldAim')),inv(pressed('R'))),
                    announce('Change',139.,.88))])]))
