"""ION's amber portable coupler. One natural sweep, an unbroken contact plateau and an asymmetric return."""
from motion import *
PAD=vr([.041495,-.07234,.13011])
LENGTH=.09225547
GAP=.00050
ROLL=48.
def present(c,tip,pitch,yaw,bank,pinch):
    # The distal limb follows the shoulder, then absorbs the mass of the cell.
    rise=fkey(c,(0.,0.),(.075,-.062),(.236,.485),(.393,.937),(.53,1.),(.673,.993),(.768,.866),(.946,-.027),(1.,0.))
    twist=fkey(c,(0.,0.),(.10,-.085),(.25,.322),(.429,.947),(.54,1.),(.685,.98),(.761,.858),(.95,-.022),(1.,0.))
    swing=arch(c,.108,.51)-.76*arch(c,.693,.984)
    catch=bump(c,.515,.558,.633)+.58*bump(c,.652,.691,.759)
    slide=arch(c,.521,.705)
    tip=tip+vr([-.019*rise-.019*swing-.009*catch,.006*rise+.026*swing-.007*catch,.016*rise+.034*swing+.002*slide-.004*catch])
    pitch+=-5.21*rise-4.61*swing+1.86*catch
    yaw+=16.87*twist-4.08*swing+1.45*catch
    bank+=22.05*twist+4.95*swing-1.75*catch
    pinch+=.16*rise+.20*catch+.15*slide
    return tip,pitch,yaw,bank,pinch
def connect(tip,D):
    return tip+D@(PAD+vr([LENGTH+GAP,0.,0.])),D@RY(rad(-90.))@RZ(rad(ROLL))
def receive(c,tip,D,q0):
    # Leave the low carry, arc out clear of the suit, then lock the two local frames.
    blendin=fkey(c,(0.,0.),(.071,0.),(.162,.224),(.347,.933),(.490,1.),(.740,1.),(.798,.74),(.929,.084),(.986,0.),(1.,0.))
    stretch=fkey(c,(0.,.89),(.11,1.),(.283,.68),(.431,.195),(.482,.109),(.536,0.),(.685,0.),(.727,.143),(.840,.61),(1.,.85))
    twist=fkey(c,(0.,.78),(.17,.83),(.378,.21),(.495,.031),(.533,0.),(.692,0.),(.835,.75),(1.,1.))
    x,A=connect(tip,D)
    x=x+D@vr([.211*stretch, .064*stretch, -.198*stretch*stretch-.061*arch(c,.687,.848)])
    A=RZ(rad(-14.*twist))@RX(rad(-41.*twist))@A
    G=A@RZ(rad(-95.))@grip_frame('l')
    return (blendin,x-G@q0[21:24]*.001,G,q0,.428+.46*stretch)
