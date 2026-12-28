"""ICE-01 conditional geometry. Eight-axle service tipper. Metres, Z up.
Only math is imported here so Blender, the editor and tests use the same pivots.
"""
from math import sin,cos,atan2,hypot,radians
AXLES=(13.36,9.31,6.09,1.92,-1.31,-7.71,-10.89,-14.07)
BASE=(-14.45,0.,3.803)
LUG=(12.891,3.616,1.953)
ANCHOR=(4.108,3.616,3.081)
TILT=18.0
def joint(side,angle):
    """Return the barrel end, pin end, pitch (radians) and center-to-center length."""
    a=radians(angle)
    dx,y,dz=LUG
    x=BASE[0]+dx*cos(a)-dz*sin(a)
    z=BASE[2]+dx*sin(a)+dz*cos(a)
    X,Y,Z=ANCHOR
    return (X,Y*side,Z),(x,y*side,z),atan2(z-Z,x-X),hypot(x-X,z-Z)
