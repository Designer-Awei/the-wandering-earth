"""Cargo-gate firefight. Close movable sounds are mono for the UE attenuation model."""
from bench import *
OUT=None
I='02'
def put(k,x,desc,lu,pk,gain,notes='',loop=False,mix=.70):
    y=clip(x,lu=lu,ceiling=pk,soft=mix,loop=loop)
    return publish(k,y,desc,I,'loop' if loop else 'world',gain,notes,out=OUT)
def one(key,i,d,speed=1.,lo=32,hi=11900):return layer(key,d,speed,lo,hi,min(.035,d*.31),.00045,mark=i,ch='m')
def rt(key,start,d,speed=1.,lo=40,hi=11900):return layer(key,d,speed,lo,hi,min(.035,d*.28),.0022,t=start,ch='m')
def gate():
    reset()
    # Electromagnetic unlock drives two steel pawls. Use the mechanical switch, lock and a detuned plate.
    m=Bus(.704,1)
    m.add(one(3063,0,.113,.85,65),0,-3)
    m.add(one(378,1,.166,.85,160),.032,-6)
    m.add(one(1988,0,.184,.67,150),.071,-1.4)
    m.add(pulse(.181,82,95,.009,.043),.071,-4)
    m.add(one(1771,0,.39,.62,85,5500),.084,-6.5)
    m.add(one(3061,2,.166,.83,75),.175,-7)
    m.add(resonance(.37,[367,521,733,1887],.063),.108,-17)
    m.add(room(m.y[:N(.22)],'cargo',13),.009,-15)
    y=m.shape(exit=.08)
    put('GateLatch',y,'双闸栓弹开，落在门框上',-15,-3.5,.73,'由门框机发声。与 Clear 状态提示同帧也可辨认。')
    reset()
    m=Bus(1.082,1)
    m.add(one(1490,0,.459,.84,120,8100),0,-6)
    m.add(rt(1134,1.883,.812,.61,89,6800),.025,-9,gainshape=[(0,-8),(.055,0),(.61,0),(.798,-8)])
    m.add(rt(1711,3.51,.862,1.13,52,3800),.009,-6.4)
    m.add(rt(2359,.411,.728,.79,284,5300),.076,-10.0)
    # Phase-coherent harmonic lift of the motor load, softened by the frame.
    t=T(.83); f=84.+66.*(1-np.exp(-t/.089))-63*np.exp(-np.maximum(0.,.822-t)/.09)
    ph=np.cumsum(f)*2*np.pi/SR
    motor=(np.sin(ph)+.24*np.sin(2*ph+.12)+.3*np.sin(4*ph-.3)+.09*np.sin(12*ph))*(1+.042*np.sin(2*np.pi*41*t))
    m.add(fade(motor,.075,.092),.015,-14)
    m.add(one(53,1,.28,.67,70,4900),.74,-4)
    m.add(one(359,1,.223,.74,161,5800),.798,-8.6)
    m.add(pulse(.197,62,104,.02,.067),.772,-2.7)
    m.add(room(m.y[:N(.86)],'bay',22),0,-14)
    put('GateMotor',m.shape(.002,.079),'气动助推门，卷轨开始滑行后限位块落位',-16,-3.8,.588,'开门启动时播放一次，止挡重音在 0.77 秒。')
def rover():
    reset()
    m=Bus(.764,1)
    # Stagger the four banks of tyre rollers. They scrape and flex against the floor in an uneven rhythm.
    fwd=rt(1287,3.19,.748,1.04,58,1580)
    m.add(fade(fwd,.027,.067),0,-3.8)
    m.add(fade(rt(140,6.8,.713,.85,480,6700),.021,.089),.014,-15)
    m.add(rt(1316,4.01,.514,1.21,96,2700),.09,-8.4)
    for i,t in enumerate([.019,.086,.151,.212,.269,.323,.375,.427,.48,.533,.589,.65]):
        q=layer(f'impactSoft_medium_{i%5:03d}',.069,1.24+(.03*i),70,1550,.018,.0006,autostart=True)
        m.add(q,t,-12.6+(i%3)*.95)
        m.add(rt(1287,4.8+i*.086,.046,1.3,113,1085),t+.023,-19+i%5)
    t=T(.675);p=2*np.pi*np.cumsum(182+68*np.sin(3.6*t))/SR
    m.add(fade(np.sin(p)+.34*np.sin(3*p+.08)+.14*np.sin(7*p-.1),.094,.12),.028,-20)
    m.add(room(m.y[:N(.64)],'cargo',5),0,-17)
    put('RoverRoll',m.shape(.012,.071),'运输机轮组滚动，悬挂轻碰地面',-17,-4.2,.313,'移动时触发，轮地频率已分组，单次间隔宜大于 0.51 秒。')
    reset()
    m=Bus(.453,1)
    # An electromagnetic response with an up-down interval. Keep the mechanism audible over the confirmation.
    m.add(one(3061,0,.107,1.41,270,6300),0,-9.5)
    m.add(one(1987,2,.138,.91,160,6200),.036,-12)
    m.add(one(3063,1,.125,1.17,260,4800),.212,-14.5)
    for i,(f,a,d,st) in enumerate([(515,.016,.098,57),(768,.117,.176,-82)]):
        t=T(d); ph=2*np.pi*(f*t+st*.022*(1-np.exp(-t/.022)))
        sig0=(.63*np.sin(ph)+.28*np.sin(2*ph+.46)+.14*np.sin(3*ph+.81))*np.exp(-t/.11)
        m.add(fade(sig0,.004,.037),a,-6.2+i*.8)
    m.add(resonance(.25,[779,1400,2610],.054),.166,-19)
    m.add(room(m.y[:N(.27)],'cargo',42),0,-19)
    put('RoverAck',m.shape(.0008,.055,84,8900),'运输机对接指令回执，伺服后跟两段短音',-16.2,-4.4,.383,'快速识别笨笨开始带路，避开玩家击中提示的频段。',mix=.33)
def raider():
    for v in [0,1]:
        reset()
        m=Bus(.545+v*.032,1)
        # A lighter upper-mid response and a sharp report from across the room. No close stock conduction.
        a=one('G_31P',v,.26,1.12+v*.041,137,7380)
        b=one('D_24P',3*v,.149,.94-v*.029,515,11400)
        c=one('C_28P',3-v,.24,1.025+v*.01,92,2100)
        dry=Bus(.258,1)
        dry.add(a,.001,-1.8)
        dry.add(b,.0005,-4.6)
        dry.add(c,.002,-2.7)
        dry.add(pulse(.108,144+v*5,162,.007,.026),.0016,-5.8)
        dry.add(one(1987,v,.076,.87+v*.091,250,6270),.041,-15)
        snd=eq(dry.shape(.00031,.05,73,9330),(357,-2.3,1.1),(1450,2.,.86))
        m.add(snd,0,-1.4)
        m.add(room(snd,'cargo',40+v),.001,-6.7)
        m.add(room(snd,'bay',210-v),.022,-13.5)
        m.add(one(1771,0,.304,1.05+.15*v,645,7200),.03,-23)
        y=m.shape(.00045,.085,85)
        put('RaiderD'+str(v+1),y,'袭击者舱内单次开火，'+('近墙反射' if v==0 else '钢梁反射'),-14.8,-2.85,[.228,.328][v],'单声道供 UE 空间化，4.4 米内全响，35 米消失。')
    reset()
    m=Bus(.847,1)
    a=one('C_36P',0,.236,.89,128,3510)
    m.add(ramp(a,[(.0,-23),(.029,0),(.16,0),(.22,-14)]),0,-8)
    m.add(room(a,'bay',721),0,-4)
    m.add(room(a,'shaft',72),0,-7)
    m.add(one(1771,1,.25,.577,500,3600),.091,-18)
    y=fade(eq(m.y,(183,2.5),(1600,-1.4)),.008,.18)
    put('RaiderDOff',y,'远处射击经钢梁和井道传回的散射声',-16.2,-3.8,.146,'枪声反射专用，避免改变实际开火次数。')
    reset()
    n=12.3; extra=.56;m=Bus(n+extra)
    m.add(rt(3598,19,n+extra,.93,80,2900),0,-31)
    m.add(rt(1032,.83,n+extra,.86,36,800),0,-28)
    for i,(at,sel,span,speed,p)in enumerate([
        (.74,('G_24P',0),.348,.98,-.74),(2.843,('C_27P',0),.48,.86,.59),(4.7,('C_28P',1),.28,1.02,-.26),
        (5.135,('G_31P',1),.18,.89,-.2),(6.439,('P_34P',2),.56,.92,.74),(8.745,('C_27P',3),.397,.93,-.56),
        (9.755,('G_24P',1),.224,1.07,-.26),(11.035,('P_34P',1),.377,.81,.4)]):
        a=one(sel[0],sel[1],span,speed,104,2460)
        m.add(a,at,-7-(i%3)*1.35,p)
        m.add(room(a,'shaft',i+51),at,-6.-(i%3),p*.68)
        m.add(room(a,'bay',i+19),at,-10.,p*.15)
    for t,q,p in [(1.58,1806,.13),(7.99,1808,-.34),(10.87,1807,.41)]:
        b=layer(q,.79,.52,38,1350,.065,.002,autostart=True)
        m.add(b,t,-9,p);m.add(room(b,'shaft',q),t,-7,p*.62)
    y=loopfold(band(m.y,53,4330),N(n))
    put('RaiderBed',y,'远端厂房分组交火，钢梁反射与沉闷冲击',-17.6,-3.8,.119,'第二章敌人警戒或战斗时循环，清场后淡出 0.8 秒。',True)
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    gate();rover();raider()
