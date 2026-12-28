"""Station 07 freight apron. All measurements are Unreal centimetres.
The HUD map, collision fixtures, AI movement and offline surveys consume one plan.
This module can also be imported without the Unreal Python module.
"""
from typing import NamedTuple
from math import sin,cos,radians

OFFSET=-5600.
START=(-8281.,-24.,97.,0.)
HOIST=(-8208.,-335.,.68)
DOG=(-7815.,-382.,1.53)
GATE=(-750.,0.,1.1)
GATE_MARK=(-750.,0.,269.)
EXIT=(-499.,0.,137.)
TERMINALS=((-6370.,-1598.,116.),(-2940.,-1580.,116.))
SWITCH_RANGE=175.
# west, east, half-width, underside of ceiling
ROOMS=((-9040.,-7150.,532.,447.),(-7150.,-2480.,1770.,846.),
       (-2480.,-1630.,930.,623.),(-1630.,-440.,532.,447.))
MAIN_PATH=((-8281.,-24.),(-7280.,-24.),(-6750.,8.),(-6040.,32.),(-5170.,-45.),
           (-4430.,-104.),(-3360.,-55.),(-2630.,-34.),(-1630.,-22.),(-960.,0.),(-503.,0.))
SIDE_PATH=((-8281.,-24.),(-7930.,-74.),(-7400.,-85.),(-6895.,-323.),
           (-6815.,-1210.),(-6370.,-1470.),(-5575.,-1300.),(-4580.,-1280.),
           (-3610.,-1300.),(-2940.,-1460.),(-2600.,-1060.),(-2560.,-471.),
           (-2060.,-341.),(-1310.,-380.),(-958.,-352.),(-945.,0.),(-503.,0.))
DOG_MAIN=((-7815.,-382.),(-7560.,-382.),(-7210.,-306.),(-6550.,-283.),(-6240.,-363.),(-4860.,-363.),(-4500.,-310.),(-3770.,-313.),(-3570.,-373.),(-3020.,-373.),(-2600.,-316.),(-1680.,-316.),(-1370.,-390.),(-1114.,-363.))
DOG_SIDE=((*DOG_MAIN[:2],(-6760.,-423.),(-6760.,-1146.),(-6228.,-1146.),
           (-4960.,-1146.),(-4000.,-1146.),(-2842.,-1146.),
           (-2610.,-1146.),(-2610.,-423.),(-2220.,-34.),
           (-1665.,-34.),(-1500.,207.),(-1260.,207.)))
# At these passages the vehicle can change aisles without crossing a bulkhead.
CROSSINGS=(-6760.,-5240.,-3720.,-2610.)
BARRIERS=((-6060.,-932.,802.,108.,334.),(-4490.,-890.,848.,117.,304.),(-3100.,-932.,682.,105.,326.))
TRUCK=(-4980.,1280.,0.)
class Guard(NamedTuple):
    team:int
    home:tuple
    push:tuple
    flank:tuple
    hide:tuple
    heading:float
    delay:float
    gap:float
    cue:float
    force:float
    reach:float
    speed:float
    strength:float

# Slots 1–7 are already bound in the level. Keep their order, especially the
# close-up on 1 and the cargo interlock operator on 4. Slots 8–10 join team 1.
ENEMIES=(
  Guard(1,(-7470.,68.),  (-7500.,-155.),(-7400.,211.), (-7330.,39.),181.,.67,1.94,.718,7.8,2230.,231.,4.73),
  Guard(1,(-6992.,221.), (-6680.,263.), (-6595.,564.), (-6840.,353.),188.,1.33,2.28,.786,8.7,2470.,293.,4.72),
  Guard(2,(-5620.,143.), (-5390.,-150.),(-5230.,165.), (-5520.,309.),176.,.64,2.17,.71,8.8,2980.,270.,5.22),
  Guard(2,(-4860.,692.), (-5365.,571.), (-4250.,745.), (-4780.,520.),191.,1.41,2.44,.85,9.3,3100.,301.,6.12),
  Guard(2,(-3930.,-575.),(-3740.,-958.),(-3660.,-195.),(-3850.,-712.),158.,.55,2.12,.716,8.5,2820.,287.,4.65),
  Guard(3,(-2630.,300.), (-2140.,651.), (-2290.,131.), (-2465.,350.),184.,.62,2.04,.696,8.4,2910.,304.,5.19),
  Guard(3,(-1550.,-68.), (-1840.,-220.),(-1290.,301.), (-1470.,16.),169.,1.11,1.87,.663,9.1,2860.,248.,6.25),
  Guard(1,(-7030.,-144.),(-7108.,-115.),(-6800.,-119.),(-6960.,-92.),174.,1.93,2.66,.79,6.3,2310.,260.,4.6),
  Guard(1,(-6360.,112.), (-6540.,132.), (-6170.,121.), (-6470.,181.),184.,2.58,2.61,.81,6.5,2570.,271.,4.75),
  Guard(1,(-5890.,-624.),(-6170.,-554.),(-5770.,-723.),(-6278.,-673.),167.,3.28,2.81,.85,6.4,2760.,281.,4.8))
PHASE_OFFSETS=(.22,1.48,2.51,.72,1.78,.34,1.27,2.94,4.09,5.12)
WAVE_ENDS=tuple(sum(g.team<=tier for g in ENEMIES) for tier in (1,2,3))
# label, x, y, horizontal size x/y, height, yaw, number of loads
CARGO=(
  ('BulkReturn',-8894.,252.,214.,237.,149.,0.,2),('Unsent',-8862.,0.,195.,216.,136.,-2.,1),
  ('ColdStore',-8927.,-249.,183.,203.,128.,3.,1),('Reserve',-8607.,343.,135.,149.,94.,0.,1),
  ('Ports',-8646.,-380.,168.,186.,117.,3.,1),
  ('LiftPallet',-8127.,283.,208.,230.,145.,-6.,2),('Repair',-7910.,303.,133.,148.,92.,4.,1),
  ('OpenKit',-7790.,-202.,115.,133.,83.,1.,1),('Transit',-7620.,408.,152.,171.,111.,5.,1),
  ('InsideCorner',-7210.,399.,153.,171.,122.,-2.,2),
  ('Breakwater',-6520.,-687.,178.,203.,146.,-3.,2),('TowLine',-6160.,337.,190.,207.,146.,3.,2),
  ('SmallTools',-6310.,291.,95.,153.,87.,1.,1),('CentrePallet',-5930.,-142.,145.,183.,98.,0.,1),
  ('BulkPower',-5510.,-691.,237.,206.,152.,0.,1),
  ('ServiceA',-6010.,-1644.,213.,161.,143.,0.,2),('ServiceB',-4840.,-1610.,278.,191.,135.,0.,1),
  ('ServiceC',-4160.,-1572.,181.,170.,151.,-2.,2),('ServiceD',-3305.,-1629.,191.,160.,91.,-3.,1),
  ('WheelChock',-5900.,757.,181.,197.,136.,-2.,1),
  ('Breakout',-4585.,226.,206.,230.,144.,3.,2),('LatchBox',-4780.,238.,149.,183.,112.,0.,1),
  ('SpareHarness',-4425.,-687.,209.,197.,146.,-2.,2),('PressureLink',-4200.,-692.,187.,175.,116.,0.,1),
  ('DockPod',-3370.,342.,204.,226.,137.,-4.,2),('MeterCases',-3555.,310.,129.,156.,92.,0.,1),
  ('RightStore',-3125.,1305.,223.,239.,153.,3.,2),('RightTools',-2955.,1066.,159.,183.,108.,0.,1),
  ('FerryKit',-2870.,-673.,146.,182.,118.,-1.,2),
  ('StationPod',-2055.,-670.,184.,179.,159.,1.,2),('TurnPocket',-1820.,434.,152.,179.,125.,-3.,2),
  ('Trolley',-1152.,-187.,125.,144.,101.,0.,1),('Hydraulics',-1042.,374.,153.,164.,108.,-4.,2))
# low steel partitions. Tile meshes always use separate, matching collision.
PADS=((-6260.,689.,231.,86.,102.,-7.),(-6035.,656.,220.,83.,101.,-7.),
      (-5150.,-184.,250.,82.,99.,5.),(-4110.,179.,225.,91.,108.,0.),
      (-3320.,-192.,243.,91.,97.,0.),(-2707.,766.,207.,103.,101.,-4.),
      (-1870.,184.,180.,88.,87.,-4.))
# Large props with known, authored collision. The last two close the sides of
# the physical moving gate, leaving a 3 m aperture that its own bars can lock.
HARD=((-8208.,-335.,180.,204.,130.),(-4980.,1280.,2148.,608.,643.),
      (-6370.,-1698.,186.,104.,211.),(-2940.,-1698.,186.,104.,211.),
      (-752.,348.,72.,395.,356.),(-752.,-348.,72.,395.,356.))
def solids():
    for k,x,y,w,d,h,r,n in CARGO:yield k,x,y,w,d,h*n,r
    for i,(x,y,w,d,h,r) in enumerate(PADS):yield 'Buffer'+str(i),x,y,w,d,h,r
    for i,(x,y,w,d,h) in enumerate(BARRIERS+HARD):yield 'Bay'+str(i),x,y,w,d,h,0.
def polygon(x,y,w,d,r=0.):
    c,s=cos(radians(r)),sin(radians(r))
    return [(round(x+u*w*c-v*d*s,3),round(y+u*w*s+v*d*c,3))
            for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
def outline():
    low=[(x,-half)for a,b,half,z in ROOMS for x in (a,b)]
    return low+[(x,-y)for x,y in reversed(low)]
def relay(P):
    from sector import vars0,VEC,INT,FLAG,REAL,BL,u
    tag='R4   Ground dispatch'
    vars0(P,'DockZone DockBypass GuideStep','R4   Ground dispatch',INT,0)
    vars0(P,'GuideWaiting GuideAtPanel',tag,FLAG,False)
    vars0(P,'GuideSpot LastHostile',tag,VEC,None)
    P['ThreatTime']=(REAL,-99.,tag)
    P['DockTurnTime']=(REAL,-99.,tag)
    P['DockLastSlot']=(INT,0,tag)
    for i in range(1,len(ENEMIES)+1):
        k='DockGuard'+str(i)
        P[k]=(BL.get_object_reference_type(u.Actor),None,tag,k,True)
    return P
