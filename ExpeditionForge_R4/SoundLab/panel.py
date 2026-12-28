"""Mechanical panel, cockpit, and narrative accents. One family of original instrument resonators.
Use restrained notes, short enough that hand and weapon transients stay legible.
"""
from bench import *
from ordnance import p
from gallery import rt
from orbital import charging
OUT=None
def emit(k,m,title,scene,gain,lu=-18.4,pk=-5.2,comment='',low=63,high=10100,entry=.001,exit=.093,side=.89,soft=.52):
    x=m.shape(entry,exit,low,high)
    y=clip(width(x,side),lu,pk,soft)
    return publish(k,y,title,scene,'oneshot',gain,comment,out=OUT)
def partial(hz,d,decay,attack=.003,colour=1.):
    t=T(d);p0=2*np.pi*hz*t
    bell=(np.sin(p0)+.17*colour*np.sin(p0*2.001+.19)+.083*colour*np.sin(p0*3.011+.24)+.043*np.sin(p0*4.36))
    return fade(bell*np.exp(-t/decay),attack,min(d*.25,.067))
def signal_family():
    for key,vol,desc,cues,lu,contact in [
        ('Start',.52,'开始、接通，电容上电',[(.016,392,.241,.071,-7.1),(.081,587.33,.241,.087,-13.7)],-19.51,0),
        ('End',.71,'结束，状态回落，两枚低音收束',[(.058,329.63,.49,.123,-7.7),(.168,220,.51,.138,-12.7)],-19.2,1),
        ('Clear',.56,'操作成功，确认与存储反馈',[(.039,659.26,.234,.076,-8.9),(.085,987.77,.39,.099,-12.6)],-20.24,2),
        ('View',.34,'观察机位或面板切换',[(.054,694,.174,.052,-17.2)],-22.83,3),
        ('Tick',.45,'仪表刻度轻触',[(.022,869,.118,.031,-16.1)],-23.58,4),
        ('Warning',.322,'危险，短促双提醒',[(.018,853,.148,.084,-7.7),(.228,853,.167,.09,-7.1)],-18.4,5),
        ('OnTrack',.531,'航向标稳定，等待确认',[(.038,293.66,.364,.094,-12.5),(.048,440,.274,.088,-12.4),(.161,587.33,.324,.102,-9.6)],-18.6,6)]:
        reset();m=Bus(duration(key))
        kidx=[(3061,0),(3063,1),(2026,0),(3062,2),(2026,3),(1092,1),(3061,2)][contact]
        x=p(*kidx,.102,.971+.016*contact,180,6890)
        m.add(x,.001,-5.7)
        if key in ('Tick','View'):
            m.add(p(575,contact,.107,1.114,516,6600),.021,-11.4)
            m.add(p(13,3,.098,1.049,249,4250),.041,-16)
        if key=='Clear':
            m.add(p(3063,1,.117,.983,357,6360),.042,-10.7)
            m.add(p(13,2,.129,1.037,235,2780),.014,-13.3)
        if key=='OnTrack':
            m.add(p(1824,0,.173,.769,530,6010),.013,-9.43)
            m.add(p(1092,2,.208,.867,88,3230),.025,-10.5)
            m.add(pulse(.229,92,46,.016,.064),.033,-15.6)
        if key=='Warning':
            m.add(rt(952,.18,.291,.919,340,3810),.034,-17.8)
            m.add(resonance(.169,[1514,2344,3438],.028,618),.213,-16.2)
        for s,hz,d,tau,g in cues:
            q=1. if contact in (3,4,5)else .78
            bias=0. if contact in (3,4,5)else -3.6
            m.add(partial(hz,d*q,tau*q,.003 if contact not in (3,4)else .0011),s,g+bias)
        m.add(room(m.y[:N(.41)],'cab',110+contact),.005,-22.63)
        if contact in (1,2,6):
            m.add(room(m.y[:N(.357)],'pa',36+contact),.018,-25.5)
        emit(key,m,desc,'07'if key=='OnTrack'else '01–07',vol,lu,-5.8 if contact in (3,4) else -5.22,
            '面板或任务状态变化。避免同一帧连续触发。',low=103 if key!='OnTrack'else 46,high=8370,soft=.38)
def mechanical():
    reset()
    m=Bus(duration('Wipe'))
    # R4 cockpit reaches turnaround after 0.827s and returns after 1.654s. UE plays at 0.944x.
    # The real motor's first and second reversals are at 3.298 and 4.144 seconds in BSB 3112.
    y=raw(3112,t=2.543,dur=1.541,ratio=1.093)
    y=eq(band(y,76,7410),(337,-1.84),(3740,-1.17))
    m.add(fade(width(y,.79),.035,.042),.014,-4.1)
    a=rt(1509,1.369,1.488,.938,119,3100)
    m.add(fade(a,.041,.094),.022,-14.71,-.035)
    for j,(st,coef) in enumerate([(.028,1),(.752,-1)]):
        t=T(.713);vel=np.sin(np.pi*t/.713)**.91
        # Moving snow along the blade edge is quiet behind the real motor reversal.
        swish=rt(2219,.617+j*.637,.713,.67,333,5250)
        m.add(vel*swish,st,-24.17,coef*np.cos(np.pi*t/.713)*.39)
        m.add(fade(noise(.642,27+j,711,4430),.212,.249),st+.031,-27.4,.15*coef)
    m.add(room(m.y[:N(1.36)],'cab',164,.91),0,-18.)
    emit('Wipe',m,'驾驶室雨刮，雪层摩擦、胶条反压和真实换向马达','01',.163,-18.9,-5.38,'驾驶室 .163、外景 .093，音高 .944，覆盖完整往复周期。',exit=.039)
    reset()
    m=Bus(duration('Ratchet'))
    m.add(p(1092,1,.167,.753,86,3910),.007,-8.1)
    m.add(rt(1133,1.155,.894,.669,156,5810),.138,-13.6,.047)
    m.add(rt(3224,14.35,.912,1.483,70,736),.074,-10.6,gainshape=[(0,-11),(.26,0),(.627,0),(.91,-12)])
    for i,at in enumerate([.021,.201,.334,.436,.534,.617,.697,.779,.88,1.058]):
        m.add(p(1824,i%6,.115,.785+.023*i,320,6230),at,-8.4+(i%3)*.5,.054*(-1)**i)
        m.add(pulse(.112,151,105,.012,.022,.002),at+.005,-12.1-(i%3)*.2)
    m.add(p(3062,0,.234,.689,84,4890),1.052,-5.)
    m.add(p(1506,0,.174,.732,153,5670),1.108,-5.6)
    m.add(room(m.y[:N(1.09)],'cargo',360),.007,-14.2)
    emit('Ratchet',m,'点火扳柄，棘爪滑过齿盘并锁定','07',.47,-16.9,-3.82,'齿盘由慢到快，末端落锁。用于片内手部细节。',low=53)
    reset()
    m=Bus(duration('Impulse'))
    # Heavy case lands through its protective rubber tray. Contact precedes the hanging chains.
    m.add(p(1836,0,.374,.559,34,2310),0,-4.8)
    m.add(p(1108,0,.338,.477,64,2570),.006,-6.2,.083)
    m.add(p(1776,0,.358,.44,143,4220),.017,-9.2,-.034)
    m.add(pulse(.412,48,93,.035,.105,.0027,harm=.47),.01,-5.11)
    m.add(pulse(.229,93,195,.019,.057,.0024,harm=.33),.032,-8.8)
    m.add(p(3062,0,.246,.635,173,4590),.093,-10.1,.217)
    m.add(p(359,2,.478,.813,426,6590,ch=None),.127,-16.7,-.148)
    m.add(p(53,1,.371,.545,251,3790),.195,-16.8)
    m.add(pulse(.277,56,73,.039,.075,.006,harm=.25),.183,-14.5)
    m.add(room(m.y[:N(.31)],'cargo',643,.83),.005,-9.4)
    m.add(room(m.y[:N(.27)],'shaft',785,1.),.019,-12.1)
    m.add(rt(1714,39.24,1.81,.654,42,414),.038,-14.6,gainshape=[(0,-18),(.157,-2),(.47,-7),(1.1,-18),(1.78,-34)])
    m.y=eq(m.y,(3620,-1.52))
    emit('Impulse',m,'载荷落地，低频传入结构，吊带与护框依次回弹','02/07',.49,-16.22,-3.17,'适配货箱与点火装置，不增加第二次落地。',low=30,exit=.199)
    reset()
    m=Bus(duration('Shell'))
    m.add(p(1773,0,.246,.691,170,6310),0,-6.7)
    m.add(p(1299,2,.174,.557,223,7980),.014,-5.6)
    m.add(p(2205,3,.31,.624,240,6750),.027,-9.9,-.311)
    m.add(pulse(.313,70,153,.019,.068,.003,harm=.32),.014,-5.1)
    m.add(p(387,0,.37,.625,1630,7270),.057,-13.4,.24)
    m.add(p(1490,0,.3,.665,318,3360),.121,-14.)
    m.add(room(m.y[:N(.247)],'cargo',519),.002,-12.8)
    emit('Shell',m,'装置外壳断开，残余应力释放','02/04',.61,-17.28,-4.09,'兼容旧故障事件，重型单位使用 CoreBreak。',low=39)
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    signal_family();mechanical()
