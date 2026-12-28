"""Lightweight movement channels for the common bay. Only sampled on entry and exit."""
from core import *
from berth_rows import *
def emit(k,a,b,n,at):
    rows=[(a+(b-a)*i/n,at(a+(b-a)*i/n)) for i in range(n+1)]
    def channel(j):
        c=u.RichCurve()
        c.set_keys([props(u.RichCurveKey(),time=float(t),value=float(p[j]),interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)for t,p in rows])
        return c
    dst=curvepath(k)
    o=new(dst,u.CurveVector,u.CurveVectorFactory())
    props(o,float_curves=[channel(j)for j in range(3)])
    save(o)
    error=max(math.dist(xyz(o.get_vector_value(t)),p) for t,p in rows)
    assert error<.004,(k,error)
    return [dst,n+1,error]
def run():
    result=[]
    for key,points,n in [('In',BOARD,185),('Out',RELEASE,180),('Return',RETURN,112),('Egress',CREW_EXIT,620),('Face',CREW_FACE,620)]:
        a=points[0][0];b=points[-1][0]
        result.append(emit(key,a,b,n,lambda t:sample(points,t)))
        if key in ('In','Out'):
            result.append(emit('Suit'+key,a,b,n,lambda t:offset(t,key=='Out')))
    return dict(curves=result,seat=BACK_RIDE,rows=ROWS)
