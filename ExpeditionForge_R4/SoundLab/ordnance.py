"""Playable close-fire stems. Real outdoor shots are broken into muzzle, report and receiver stems.
The suit path instead monitors low-pass stock recoil, the moving bolt and body-shell reflections.
All four attacks are recorded separately. UE owns cadence, pitch jitter, sustained report and release.
"""
from bench import *
from gallery import one,rt
OUT=None
aero='02'; orbit='04'
def put(k,x,title,space,vol,lu,cap=-3.45,soft=.68,loop=False,note=''):
    ksec=duration(k,len(x)/SR)
    if abs(len(x)-N(ksec))>1:raise ValueError((k,len(x),N(ksec)))
    y=clip(x,lu,cap,soft,loop)
    return publish(k,y,title,orbit if space else aero,'loop'if loop else 'oneshot',vol,note,out=OUT)
def p(k,j,d,ratio=1.,lo=38,hi=12200,ch='m',early=.00065):
    return layer(k,d,ratio,lo,hi,min(.024,d*.28),.00036,mark=j,ch=ch,early=early)
def segments(d,parts):
    m=Bus(d,1)
    for x,t,g in parts:m.add(x,t,g)
    return m.y
def dryfire(mini,j,space):
    # Two independent close-mic transients. The near mic supplies mass, the second captures the pressure crack.
    rate=(1.,1.023,.982,1.007)[j]
    d=.237
    b=Bus(d,2)
    if mini:
        msrc,mp=('X_39P',j%3)
        midsrc,midp=('N_30P',j%2)
        # Choose direct first arrivals only. A later, brighter rack return identifies the sidearm.
        crsrc,crp=[('F_41P',0),('X_31P',0),('F_41P',4),('X_31P',2)][j]
        low=p(midsrc,midp,.159,.728*rate,39,880)
        center=p(msrc,mp,.157,.828*rate,150,4400)
        crack=p(crsrc,crp,.106,1.06*rate,1870,14550)
        snap=p('A_42P',j%2,.103,1.07*rate,790,9300)
    else:
        low=p('C_28P',[1,0,3,2][j],.139,.932*rate,43,1110)
        center=p('D_32P',j%2,.153,1.022*rate,185,5860)
        src,pt=[('D_24P',0),('E_18P',0),('D_24P',3),('E_18P',1)][j]
        crack=p(src,pt,.084,.943*rate,1440,15500)
        snap=p('P_30P',j,.108,1.155*rate,910,10100)
    if mini:
        kick=pulse(.21,67*rate,136,.014,.052,.00165,phase=.11*j,harm=.34)
        slap=pulse(.14,139*rate,251,.008,.022,.0006,phase=.54,harm=.18)
    else:
        kick=pulse(.143,86*rate,182,.0102,.035,.00115,phase=.09*j,harm=.27)
        slap=pulse(.124,176*rate,151,.007,.016,.0006,phase=.19*j,harm=.18)
    # Anchor sub and room pressure together, their uncontrolled phase must not remove the leading impulse.
    if np.dot(low[:N(.028)],kick[:N(.028)])<0:low=-low
    if np.dot(center[:N(.016)],slap[:N(.016)])<0:center=-center
    if space:
        low=band(low,0,610)
        center=band(center,0,2280)
        crack=band(crack,100,4040,3)
        snap=band(snap,0,3480,3)
    b.add(low,0,-9.6 if mini else -8.8,None,'short')
    b.add(kick,.00065,-9.9 if not space else -8.15,None,'short')
    b.add(center,.00076,-11.3 if not space else -12.7,None,'short')
    b.add(slap,.001,-14.7 if not space else -12.9,None,'short')
    b.add(snap,.0015,-14.6 if not space else -18.7,None,'short')
    b.add(crack,0,-13.2 if not space else -21.4,None,'short')
    if mini:
        # Close powder snap sits above the slide. Cross-cut against three individually different pressure attacks.
        sharp=p('D_24P',0 if j%2==0 else 3,.053,1.103*rate,2740,14110)
        b.add(band(sharp,0,6980) if space else sharp,.0004,-16.9 if not space else -22.1,None,'short')
    if space:
        b.add(resonance(.117,[293*rate,519,867,1373],.026,44+j),.002,-10.3)
        b.add(one(3062,(0 if j%2==0 else 2),.077,.82*rate,368,6880),.006,-9.4)
        b.add(pulse(.178,48,116,.021,.057,.005),.001,-15.2)
    # Short saturation shapes cone pressure without allowing a one-sample spike to dominate the gun.
    x=level(b.shape(.00021,.033,33),-4.1,'short')
    x=sat(x,1.33)
    if space:x=eq(x,(460,-2.2),(1130,1.5),(2430,-1.3))
    else:x=eq(x,(369,-3.7,.76),(1490,1.1),(3440,1.7,.82),(6230,.7))
    return x
def receiver(mini,j,space):
    r=Bus(.272)
    u=(.96,1.035,.986,1.017)[j]
    if mini:
        a=p(1987,j%3,.081,.893*u,255,9860)
        b=p(1988,0,.102,1.13*u,490,10200)
        c=p(3061,2,.09,1.16*u,210,9800)
        t=.072+j*.0018
    else:
        a=p(1988,0,.065,.98*u,460,11300)
        b=p(1987,2,.079,1.017*u,368,10220)
        c=p(3063,j%2,.084,1.19*u,328,10300)
        t=.047+j*.0015
    raw0=p(1824,(j+1)%4,.069,1.25*u,525,9300)
    metal=resonance(.126,([1416,2145,3330] if mini else [1038,1740,2416]),.028,'M'+str(j))
    r.add(a,.0003,-4.2,.07)
    r.add(raw0,.0063,-11,.19)
    r.add(c,t,-4.5,-.04)
    r.add(b,t+.007,-2.4,.09)
    r.add(metal,t+.008,-12.7,.16)
    r.add(pulse(.106,218,249,.007,.023),t+.002,-7.4)
    if mini and not space:
        r.add(p(1355,0,.074,1.306*u,2290,12990),.138,-17,.52)
    if space:
        r.add(room(r.y[:N(.16)],'shell',12+j,.51),0,-9.8)
        r.add(p(1104,j+1,.123,.923*u,257,4500),.064,-12.4,.06)
    return r.shape(.00032,.023,135,8040 if space else 13040)
def hero(k,mini,j,space):
    name=k+str(j+1)
    d=duration(name)
    hot=dryfire(mini,j,space); mech=receiver(mini,j,space)
    bus=Bus(d)
    bus.add(hot,0,-1.7)
    bus.add(mech,.014 if mini else .012,-6.9 if space else (-9.8 if mini else -11.3))
    if not space:
        # The return arrives after a dry front, not as a doubled projectile.
        early=room(hot,'cargo',2027+j+7*mini,.86)
        late=room(hot,'bay',248+j+4*mini,1.02)
        bus.add(early,0,-10.4 if mini else -11.7)
        bus.add(late,.013,-15.9 if mini else -17.5)
        bus.add(room(mech,'cargo',541+j),.005,-24)
        air=p('G_31P',j%3,d*.91,1.08+.034*j,240,6730,ch=None)
        air=fade(air,.032,.089)
        bus.add(width(air,.71),.008,-18 if mini else -20)
    else:
        q=room(hot,'shell',39+j,.65)
        bus.add(q,.001,-14.2)
        bus.add(room(mech,'glass',236+j,.6),.013,-20.3)
        mass=unit(band(noise(d,'mass'+name,41,181),0,286))
        t=T(d)
        flex=mass*np.exp(-t/(.11 if mini else .079))*(1-np.exp(-t/.021))
        bus.add(flex,.002,-21)
    shot=bus.shape(.00025,.056,31,12600 if not space else 7210)
    shot=eq(shot,(93 if mini else 109,-2.7 if space else -1.68,1.14),(344 if mini else 471,.66 if mini else 2.1,.82))
    if space:shot=eq(shot,(1850,2.1),(3560,1.7))
    vol=(.65 if space else .68) if mini else (.58 if space else .60)
    # LUFS referenced to a 400 ms gate, shot spacing is generated by UE, never baked into the clip.
    lu=(-15.3 if mini else -16.)+(.52 if space else 0)-(.46 if j==0 else 0)
    cap=(-4.5 if mini else -4.16)+(-.38 if space else 0.)
    title=('短枪'if mini else '长枪')+('舱外枪托传导'if space else '舱内近场枪口')+str(j+1)
    put(name,shot,title,space,vol,lu,cap,soft=.74,note='第一发单独取样，循环从第二种起。')
def carrier(k,mini,space):
    name=k+'Bed'
    reset()
    d=duration(name);extra=.473;length=d+extra
    bus=Bus(length)
    if not space:
        m=Bus(length)
        basefreq=6.66667 if mini else 10.
        t=0
        for i in range(math.ceil(length*basefreq)):
            ss=('P_34P'if mini else 'C_27P')
            x=one(ss,i%7,.109,.76 if mini else .918,69,3680)
            x=fade(x,.018,.029)
            m.add(x,t,-11+.65*(i%3),(-.3,.1,.24,-.17)[i%4])
            t+=1./basefreq
        bus.add(room(m.y,'bay',244+mini),0,-4)
        bus.add(room(m.y,'cargo',482+mini),0,-7)
        bus.add(band(noise(length,'tail'+name,83,351,2),0,166),0,-9)
        bus.add(rt(1032,12.6,length,.861,44,357),0,-8)
    else:
        x=rt(3598,7.952, length,.907,36,974)
        bus.add(x,0,-10)
        bus.add(noise(length,'sock'+name,54,145,2),0,-6)
        bus.add(rt(1032,13.11,length,1.097,36,274),0,-9)
        bus.add(rt(140,7.882,length,.331,103,1450),0,-15)
        bus.add(rt(1104,1.2,length,.65,77,653),0,-16)
        bus.add(room(bus.y,'shell',531),0,-12)
    y=eq(bus.y,(226,-1.),(513,-1.83))
    y=loopfold(band(width(y,.61 if space else .94),43,2190 if space else 5830),N(d))
    put(name,y,('短枪'if mini else '长枪')+('舱外连续持枪压强' if space else '舱内持续射击漫反射'),space,.39 if mini else .33,-19.3 if space else -20.1,-6.0,.42,True,'持续开火期间由 Carrier 淡入，不能替代实际射击事件。')
def release(k,mini,space):
    reset()
    name=k+'Off'; d=duration(name);m=Bus(d)
    if not space:
        u=one('N_30P'if mini else 'D_32P',1,.207,.93,73,6930)
        m.add(room(u,'bay',363),0,-4)
        m.add(room(u,'shaft',106),.022,-8)
        m.add(room(u,'cargo',352),.002,-5)
        m.add(p(1355 if mini else 1362,0,.383,1.08,1780,10800),.102,-21,.38)
        m.add(rt(3598,11.45,d,.818,50,511),0,-17,gainshape=[(0,0),(.54,-27)])
    else:
        m.add(p(1104,0,.278,.654,69,2320),.004,-15,.06)
        m.add(p(1824,0,.112,.92,290,4560),.043,-10,.14)
        m.add(p(1987,2,.124,.72,160,2670),.012,-7)
        m.add(resonance(.338,[84,196,378,920],.092,473),0,-12.7)
        x=noise(d,name,50,311,2)
        m.add(fade(env(x,np.exp(-T(d)/.136)),.005,.06),0,-7.1)
        m.add(room(m.y[:N(.225)],'glass',259,.46),0,-14)
    tail=fade(m.y,.018 if not space else .006,.19)
    put(name,tail,'停止射击，'+('压力服余震和复进簧闭合' if space else '厂房回声与弹壳落地'),space,.40 if space else .46,-21.1 if not space else -22.2,-7.2,.35,note='响应松开扳机，无额外枪击声。')
def generate():
    for mini in (False,True):
        for space in (False,True):
            k=('Ion' if mini else 'Lux')+('V' if space else 'D')
            for j in range(4):
                reset();hero(k,mini,j,space)
            carrier(k,mini,space)
            release(k,mini,space)
        # Compatibility one-shot for call sites still using the old unqualified cue.
        reset()
        k='Ion'if mini else 'Lux';d=duration(k);bus=Bus(d)
        a=dryfire(mini,1,False); b=receiver(mini,1,False)
        bus.add(a,0,-2);bus.add(b,.012,-11);bus.add(room(a,'cargo',39),0,-10.3);bus.add(room(a,'bay',130),.028,-12)
        put(k,bus.shape(.0003,.13),('短枪'if mini else '长枪')+'舱内单发完整尾音',False,.53,-15.1 if mini else -15.8,-3.4,.68)
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    generate()
