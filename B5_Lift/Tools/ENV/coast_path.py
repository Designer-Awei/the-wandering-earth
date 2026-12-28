"""Shared B4 dispatch road profile in metres."""
from math import atan2,degrees
from lift_path import interpolate
BANK=((0.,-126.),(70.,-71.),(151.,-41.),(212.,-43.),(294.,-79.),(381.,-102.),
      (444.,-122.),(566.,-204.),(631.,-237.),(803.,-259.),(934.,-322.),(1031.,-426.))
DECK=((0.,-16.),(91.,-24.),(191.,-24.),(353.,-29.),(462.,-27.),(619.,-36.),(844.,-46.),(1031.,-51.))
TRAFFIC=((152.,2.86,10.91),(218.,3.,10.39),(368.,3.14,11.42),
         (305.,-2.97,-9.47),(413.,-3.,-9.67),(541.,-2.61,-12.17),(623.,-2.83,-12.22))
def pave(x):return (x,interpolate(BANK,x),interpolate(DECK,x))
def courier(t,j):
    x0,offset,rate=TRAFFIC[j]
    x=x0+rate*min(21.,t)
    _,y,z=pave(x)
    dy=interpolate(BANK,x+.5)-interpolate(BANK,x-.5)
    dz=interpolate(DECK,x+.5)-interpolate(DECK,x-.5)
    return (x,y+offset,z+.11),(degrees(atan2(dz if rate>0 else -dz,1.)),-degrees(atan2(dy,1.))+(180. if rate<0 else 0.),0.)
