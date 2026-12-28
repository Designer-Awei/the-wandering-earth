"""Live cargo-room prop interactions, mono for the world attenuation component."""
from bench import *
from ordnance import p
from gallery import rt
from orbital import charging
def session():
    reset()
    m=Bus(1.2,1)
    # Contactor opens, two shunted arcs clear the wire. The disconnector continues coasting.
    m.add(p(1092,0,.142,.886,101,5960),.001,-4.12)
    m.add(p(952,0,.113,1.089,630,10750),.004,-3.06)
    m.add(p(1771,0,.161,1.31,848,9240),.009,-11.7)
    m.add(p(134,1,.156,1.11,384,7440),.018,-4.01)
    m.add(resonance(.186,[1214,1938,2330],.036,240),.012,-13.41)
    m.add(fade(noise(.07,'power arc',1430,9170),.001,.05),.007,-9.43)
    m.add(p(952,2,.09,.925,712,9480),.173,-5.76)
    m.add(p(952,4,.063,1.128,805,9260),.238,-9.51)
    m.add(fade(noise(.046,'short arc',1480,7540),.0008,.031),.186,-13.7)
    m.add(p(3063,0,.101,.691,74,3360),.259,-7.48)
    m.add(pulse(.23,94,159,.017,.045,.0019,harm=.38),.245,-8.62)
    m.add(charging(.774,218,-.871,.261,'relay',.21),.243,-13.56)
    m.add(rt(2118,3.08,.739,.691,128,2950),.192,-15.49,gainshape=[(0,-11),(.087,0),(.426,-12),(.7,-31)])
    m.add(room(m.y[:N(.397)],'cargo',285),.0038,-14.61)
    y=clip(eq(m.shape(.0006,.124,47,9410),(3570,-1.47)), -17.3,-4.67,.57)
    publish('RelayTrip',y,'货运舱继电器断电，首触电弧、两次噼啪和转子停机','02','world',.56,'故障断路器世界坐标。只播一次。')
    reset()
    m=Bus(.7,1)
    # Light sheet touches a rib, skates and taps the adjoining panel.
    m.add(p(1773,0,.215,1.047,132,9120),0,-4.85)
    m.add(p(53,2,.143,1.038,198,8610),.002,-5.81)
    m.add(p(1108,0,.119,1.32,244,7200),.008,-7.12)
    m.add(pulse(.114,169,86,.011,.021,.0013),.006,-13.6)
    m.add(fade(rt(2359,.706,.214,1.336,465,6940),.029,.076),.068,-12.26)
    m.add(p(1367,3,.133,.654,1070,7310),.106,-15.8)
    m.add(p(1776,1,.148,1.173,172,7850),.245,-9.73)
    m.add(p(53,1,.114,1.18,361,6570),.250,-10.79)
    m.add(p(1362,2,.117,.726,803,6690),.319,-16.43)
    m.add(room(m.y[:N(.343)],'cargo',427),.004,-15.34)
    y=clip(eq(m.shape(.0006,.119,89,8820),(3267,-1.24)),-17.84,-4.69,.52)
    publish('ClipFall',y,'检修翻盖落在钢板上，刮行后碰到相邻凸肋','02','world',.49,'接触地板当帧触发，二次撞击在 245 毫秒处。')
if __name__=='__main__':session()
