"""Mechanical dimensions and sample inputs for the editor tests, metres and degrees."""
from math import sin, pi
def clamp(v):return max(0.,min(1.,v))
def smooth(t):
    u=clamp(t)
    return u*u*(3.-2.*u)
def ring(t):
    # Washer slips clear of the rear strut, then rises above the rail.
    rise=smooth((t-.168)/.832)
    flick=sin(pi*clamp(t))
    return (1.128-.022*rise,1.672+.192*rise-.052*smooth(t*5.)*(1.-rise),
            .393+1.415*rise+.098*flick,54.26*rise,47.613*rise,12.548*rise+54.*flick)
def altitude(h):
    return (h*h-.032*.032)*4281.+37900.*max(0.,h-.29)**2
def drift(h):
    return max(0.,h-.032)*3029.+43200.*max(0.,h-.257)**2
