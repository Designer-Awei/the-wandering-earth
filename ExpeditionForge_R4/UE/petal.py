"""World-space path shared between the dolly and the loose corolla."""
from sector import *
def drift(time):
    a=clamp(div(time,4.4))
    return [bind('fall',a),bind('plume',m('MultiplyMultiply_FloatFloat',m('Sin',mul('fall',1.57079632679)),1.65)),
      bind('feint',m('Sin',mul(3.141592654,'fall'))),
      bind('petalpos',plus(vector(-92.5,3.15,99.45),scale(vector(60.5,-99.15,54.55),'plume'),
           scale(vector(5.41,3.5,4.82),'feint'))),
      bind('petalrot',rot(plus(33.23155,mul(-78.437,'fall')),plus(-21.257,mul(-293.24,'fall')),plus(56.436,mul(192.81,'fall'))))]

