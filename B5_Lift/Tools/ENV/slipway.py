"""Flight in the valley. Positions are in ground space, metres, Z up.
Derive attitude and wake from the same path with no game-time integration drift.
"""
from math import sin,cos,atan2,asin,degrees,radians,sqrt
from lift_path import interpolate,segment,ascent

# Time, longitudinal, lateral, altitude and bank about the flight axis.
# A lead crosses the port first. The larger chase ship breaks along the
# opposite diagonal a second later. Keep both clear of the second tether.
COURSES=(
 ((0.,34.,-72.,-36.,-8.), (5.46,34.,-72.,-36.,-8.),
  (7.5,34.3,-66.,-1.,-12.),(8.73,38.,-40.,91.,-27.),
  (9.54,57.,-7.,187.4,-31.),(10.31,112.,34.,322.,-18.),
  (11.72,315.,80.,690.,8.),(14.3,1190.,312.,1460.,14.),
  (21.,4442.,1206.,4146.,6.),(42.,16532.,3342.,20488.,.0)),
 ((0.,49.,36.,-38.,14.),(6.31,49.,36.,-38.,14.),
  (8.1,49.3,32.,-4.,18.),(9.49,54.,15.,89.,28.),
  (10.517,71.,-23.,243.9,35.),(11.02,97.,-51.,352.,29.),
  (12.06,251.,-117.,681.,-9.),(15.,1284.,-274.,1828.,-18.),
  (22.,4888.,-603.,5419.,0.),(42.,16344.,-1117.,21237.,-7.)))
SCALE=(1.18,1.37)
TABLES=[tuple(tuple((row[0],row[j]) for row in track) for j in range(1,5)) for track in COURSES]
def absolute(t,n):
    return tuple(interpolate(axis,t) for axis in TABLES[n][:3])
def pose(t,n):
    x,y,z=absolute(t,n)
    lo=absolute(t-.021,n)
    hi=absolute(t+.021,n)
    dx,dy,dz=[(a-b)/.042 for a,b in zip(hi,lo)]
    blend=segment(t,COURSES[n][1][0],COURSES[n][2][0])
    yaw=interpolate(TABLES[n][3],t)
    rz=radians(yaw)
    u=cos(rz)*dx-sin(rz)*dy
    v=-sin(rz)*dx-cos(rz)*dy
    pitch=-degrees(atan2(u,max(.1,dz)))*blend
    roll=degrees(atan2(v,max(.1,sqrt(u*u+dz*dz))))*blend
    return (x,y,z-ascent(t)),(pitch,yaw,roll)
def previous(t,n):
    # Relative to the *current* nozzle. Curving flight leaves vapour on the
    # previous tangent. A rigid, parented tail would turn with the airframe.
    pos=absolute(t,n)
    p,y,r=map(radians,pose(t,n)[1])
    axial=(-cos(y)*sin(p)*cos(r)-sin(y)*sin(r),-sin(y)*sin(p)*cos(r)+cos(y)*sin(r),cos(p)*cos(r))
    result={}
    for point,age in enumerate((.445,.89,1.335),1):
        before=absolute(t-age,n)
        for k,key in enumerate('XYZ'):
            d=(before[k]-pos[k])*(-1. if k==1 else 1.)
            corr=d+SCALE[n]*axial[k]*190.*point/3.
            result[f'Scout{n}_{point}{key}']=corr*(1.-segment(t,12.1,13.7))
    return result
