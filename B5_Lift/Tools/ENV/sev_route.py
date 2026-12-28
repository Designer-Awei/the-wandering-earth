"""SEV-02 / LFT local geometry in metres, time in ascent sequence seconds."""
from math import exp
from lift_path import optical, segment, interpolate, STATIONS
CX=-.68
RX=4.23
RY=9.48
GRIP=8.46
STROKE=.971
JET=12.34
# Guide shell lower plate z=-.1145. Extend the bells just outside this
# plate, leaving their mounting shoulder inset 70.5 mm in the housing.
EXIT=-.58
SPAN=13.78
# Thin tethers always belong to a specific corner. The carrier / injector
# is radially OUTSIDE the cable path, so exhaust cannot run up a cable.
CORDS=((0.,0.,.257),(-.381,-.263,.104),(.381,-.263,.104),
       (-.426,.272,.092),(.426,.272,.092),(0.,.511,.067))
def engine_xy():
    for i in (-1,1):
        for d in (-1,1):
            for off in (-.58,.58):
                yield CX+i*RX,d*(JET+off)
def cable_xy():
    return [(CX+i*RX,d*RY) for d in (-1,1) for i in (-1,1)]
def station_z(n):
    return optical(STATIONS[n])
def impulse(t,n):
    dt=t-STATIONS[n]
    return segment(dt,-.46,-.038)*(1.-segment(dt,.30,1.62))
def boost(t):
    return max(impulse(t,n) for n in range(len(STATIONS)))
def thrust(t):
    base=interpolate(((0.,0.),(2.32,0.),(2.55,.27),(2.81,.92),(3.53,1.),
        (6.7,.91),(9.32,.73),(11.27,.49),(14.,.39),(19.34,.22),(21.2,.12),
        (24.,.08),(26.5,.035),(28.17,.0),(31.41,0.),(32.46,.14),
        (34.5,.11),(35.46,.0),(42.,.0)),t)
    return base+(1.-base)*boost(t)
def magnet(t,n):
    # The carrier catches the approaching field near the bottom of the
    # exchange, runs up the inner race and releases above the top chord.
    dt=t-STATIONS[n]
    return interpolate(((-3.,-13.7),(-.33,-13.7),(-.13,-8.7),(0.,0.),
                        (.173,10.41),(.307,13.7),(3.,13.7)),dt)
def jaw(t,n):
    dt=t-STATIONS[n]
    return segment(dt,-.94,-.12)*(1.-segment(dt,.13,.55))
def shell_shift(t):
    return 2.205*(1.-segment(t,1.31,2.31)+segment(t,39.83,40.67))
def shock(t):
    return sum(exp(-((t-p-.035)/.136)**2) for p in STATIONS)
