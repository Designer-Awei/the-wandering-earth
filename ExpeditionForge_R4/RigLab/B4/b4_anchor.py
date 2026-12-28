"""Neutral positions solved in Seat_07A local space. All joints and scales remain SH reference lengths."""
from b4_hand import *
from b4_lower import *
@functools.cache
def cfg(s):return np.array(read(REP/(s+'.json')))
def heel():return cfg('Boots')
def drawgrip(n,s):
    w,g,q=handvector(n,cfg('Grip2_'+n),latch(n,s))
    # Curl less over the illuminated edge of the right rest while the buckle is parked.
    if n=='r':
        q[13]-=3.55*(1.-m.ease(s,.005,.318))
        # Reserve the chord offset between neighbouring 30 Hz IK samples while rewinding.
        w[2]+=.00086*m.bump(s,.142,.501,.848)
    return w,g,q
def railgrip(n):
    w,g,q=handvector(n,cfg('Support_'+n))
    # The front seal extends ahead of the softer rest. Keep both index pads off its face.
    w[1]-=.00298
    return w,g,q
def pullparams(h,s):
    t=m.s(s)
    return [47.1-5.16*t,9.5+1.7*t,48.-4.7*t],m.rad(30.-3.8*t),m.rad(-2.3-2.7*t)
def railparams(h):
    return [35.,11.8,43.],m.rad(29.5),m.rad(-17.5)
def refpose(atrest=True,s=1.,tilt=0.,lean=None,pitch=None,look=0.,**kw):
    p=seating(lean=lean if lean is not None else (5.7 if atrest else 6.82),pitch=pitch if pitch is not None else(5. if atrest else 29.5),look=look,**kw)
    seated_legs(p,heel(),tilt)
    for n,h in m.SIDE.items():
        if atrest:anatom(p,n,railgrip(n),*railparams(h))
        else:anatom(p,n,drawgrip(n,s),*pullparams(h,s))
    return p.finish()

