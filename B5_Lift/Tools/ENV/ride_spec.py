"""The only seat/boarding datum. World and authored meshes are in Blender metres."""
from math import sin,cos,radians
START=(-11.52,0.,1.19)
SEAT=(1.114,.312,.536)
NEIGHBOUR=(.18,-.778,.536)
FLOWER=(.626,-.834,1.286)
PIVOT=(0.,.191,.622)    # shoulder yoke pivot relative to the seat gimbal
EYE=(0.,-.128,.864)     # optical centre relative to seat gimbal
RECLINE=-13.5
SIT_TIME=1.92
LOCK_TIME=2.8
BELT_TIME=1.51
PLAY_RATE=.76
LOOK_GAINS=(.42,.66,.99,1.32,1.782,2.376,3.3)
DEFAULT_LOOK=3
EYE_CM=64.
INTERACT_RADIUS=178.
MAP='/Game/TWE/Maps/Levels/L_LFT'
GATE_OPEN=2.107
GATE_CLOSED=.686
def anchor(phi=0.):
    x,y,z=EYE
    a=radians(phi)
    return (SEAT[0]+x,SEAT[1]+y*cos(a)-z*sin(a),SEAT[2]+y*sin(a)+z*cos(a))
def unreal(p):
    return (100*p[0],-100*p[1],100*p[2])
def seated(phi=0.):
    x,y,z=unreal(anchor(phi))
    return (x,y,z-EYE_CM)
