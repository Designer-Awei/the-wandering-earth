"""All quantities in Unreal cm. Shared Blender, map, route and dashboard survey."""
from math import *
START=-68200.
PAD=10875.
DOOR=6200.
WIDTH=330.
FORE=1118.
# transition-x0, transition-x1, net offset
A=[(-62300.,-51400.,-2180.),(-30800.,-19200.,2180.)]
B=[(-62300.,-51700.,2320.),(-51600.,-43800.,1590.),(-39300.,-31200.,-1710.),(-30800.,-19200.,-2200.)]
ZA=[(-51400.,-38200.,1330.),(-37900.,-22400.,-1330.)]
ZB=[(-51500.,-43800.,470.),(-39300.,-28900.,-470.)]
YBAY=3910.
INSPECT=-41600.
def blend(x,l,u):
    t=max(0.,min(1.,(x-l)/(u-l)))
    return t*t*(3.-2.*t)
def line(data,x):return sum(v*blend(x,p,q)for p,q,v in data)
def route(x,branch=0):
    yp=B if branch else A
    zp=ZB if branch else ZA
    y=line(yp,x)
    z=line(zp,x)
    dy=(line(yp,x+1.)-line(yp,x-1.))*.5
    dz=(line(zp,x+1.)-line(zp,x-1.))*.5
    return y,z,degrees(atan2(dy,1.)),degrees(atan2(dz,hypot(1.,dy)))
def gate(x):
    return 660.*blend(x,400.,4100.)
def width(x,path):
    return 1060.-245.*path*blend(x,-56500.,-51400.)*(1.-blend(x,-32000.,-24900.))
if __name__=='__main__':
    for path in [0,1]:
        print('route',path)
        for i in range(-68000,216,3600):print(i,[round(x,2)for x in route(i,path)])

