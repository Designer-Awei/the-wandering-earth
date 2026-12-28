"""Additional readable mission cues with no independent HUD timers."""
from ps_hud import *
INDEX=read(B/'Art/Flight/Landing.json')
def tag(k,x,y,z=1.,dye=White):
    a,b=INDEX[k]['wh']
    return user('DrawTexture',ref(GAME+'/T_PS_Landing'),addx(x,-a*z*.5),addy(y,-b*z*.5),sc(a*z),sc(b*z),*INDEX[k]['uv'],dye,q('BLEND_Translucent'),1.,False,0.)
