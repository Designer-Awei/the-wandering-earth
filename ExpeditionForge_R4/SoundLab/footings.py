"""Terrain-dependent gait and orbit crossing sensor cues. Mono-compatible stereo output."""
from bench import *
from gallery import rt
from ordnance import p
from orbital import charging
OUT=None
def emit(k,m,title,scene,gain,lu=-18.7,pk=-4.48,comment='',low=46,high=12100,entry=.001,exit=.071,side=.86):
    y=m.shape(entry,exit,low,high)
    y=clip(width(y,side),lu,pk,.63)
    return publish(k,y,title,scene,'oneshot',gain,comment,out=OUT)
def footsteps(surface,j,run):
    reset()
    key=surface+('Surge'if run else 'Tread')+str(j+1)
    m=Bus(.688)
    u=[.913,1.017,.936,.955,1.04][j]
    t=(.039 if run else .058)+[.002,.013,.018,.011,.007][j]
    # The bright hardware never defines the gait. Its loose inertia follows the shin by 55–105 ms.
    sole=layer('footstep_concrete_'+f'{j:03}',.149,(1.04 if run else .876)*u,51,2720,.047,.001,autostart=True)
    m.add(p(13,[2,1,4,5,7][j],.21,.735*u,190,3190),.011,-16.77 if run else -18.83,.071)
    m.add(p(575,j,.098,.826*u,490,5190),t+.019,-21.55 if run else -24.43,(-1)**j*.084)
    m.add(p(1824,4+j,.104,.834,830,4960),t+.034,-23.4 if run else -26.6,.056)
    if surface=='Snow':
        # Compression of packed snow precedes the light shush of loose crystals displaced by the forefoot.
        at=([5.85,6.8,8.725,10.6,11.45]if run else [.325,1.325,1.925,3.175,3.9])[j]
        loose=([11.325,12.575,13.65,14.95,16.15]if run else [.525,2.925,5.325,7.675,10.25])[j]
        speed=(1.116 if run else .86)*u
        puff=rt(2890,loose-.138,.283 if run else .333,1.135*u if run else .941*u,287,8170)
        m.add(sole,0,-6.1)
        m.add(rt(3363,at-.023,.269,speed,48,6710),.001,-3.5)
        m.add(p(1319 if run else 1318,([26,1,68,93,59]if run else [128,114,100,36,39])[j],.154,.77*u,80,1320),.018,-8.1)
        m.add(pulse(.12,(77+j*3)*u,48,.016,.028,.002,harm=.46),.006,-9 if run else -11)
        m.add(fade(puff,.024,.093),t*.23,-17.9 if run else -15.33,.066*(-1)**j)
        m.add(p(2205 if j%2 else 2206,j,.087,1.48*u,629,6890),t-.013,-16.3)
        tail=layer('footstep_snow_'+f'{j:03}',.238,.838*u,169,6250,.089,.003,autostart=True)
        m.add(tail,t+.007,-19.8 if run else -18.76)
        m.add(p(3216,[1,3,7,8,10][j],.103,1.122*u,188,2470),t+.031,-12.2)
        m.add(room(m.y[:N(.172)],'snow',121+j),.016,-27.7)
        m.y=eq(m.y,(389,.1),(1640,-.19),(3280,-2.7),(6150,-3.05))
        name='冰雪地面，雪粒压实和鞋尖带起浮雪'
        scene='01'
    else:
        k=1319 if run else 1318
        idx=([70,75,89,76,59] if run else [94,105,82,57,39])[j]
        # The foot rolls onto the deck, then a magnetic click seats it against the plate.
        m.add(sole,.001,-4.14)
        m.add(p(k,idx,.236,.841*u,63,3720,early=.004),0,-3.61)
        m.add(pulse(.161,(89+j*3)*u,45,.016,.037,.002,harm=.19),.009,-9.56)
        m.add(p(1108,0,.114,.731*u,117,2710),.014,-17.86)
        m.add(p((1771,1773,1776,1771,1773)[j],j%3,.214,.64*u,244,3430),t*.36,-19.4-j*.37)
        m.add(p(1506,0,.134,.72*u,385,4620),t,-19.5 if run else -19.87)
        m.add(resonance(.152,[168+j*4,307,511,724],.03,220+j),.012,-25.2)
        m.add(room(m.y[:N(.164)],'cargo',623+j,.89),.002,-12.83)
        m.add(room(sole,'pa',41+j),.007,-19.86)
        m.add(p(3061 if j%2 else 3063,j%2,.127,.837*u,154,4170),.024,-14.6)
        m.y=eq(m.y,(285,-2.8),(723,-1.57),(2000,.74),(3130,-1.55))
        name='密封舱甲板，橡胶靴底、接缝和磁吸触点'
        scene='04'
    emit(key,m,name+('，跑'if run else '，走')+str(j+1),scene,.506 if run else .343,
         (-18.9 if run else -19.72)+[.19,.32,-.16,.08,-.12][j],-4.72 if not run else -4.33,
         '依照现有 StrideSlot 选择。失重漂浮时停播脚步。',high=8640 if surface=='Snow'else 9700,side=.83)
def boost():
    reset()
    m=Bus(.835)
    m.add(p(3063,0,.151,.82,69,3460),0,-4.6)
    m.add(p(1092,1,.158,.81,305,4670),.012,-7.45)
    m.add(pulse(.261,68,156,.021,.057,.002,harm=.37),.023,-5.46)
    m.add(p(1490,0,.468,.754,177,6410),.033,-6.13,-.24)
    m.add(p(1490,1,.426,.837,157,5920),.047,-7.6,.25)
    m.add(rt(1487,.814,.426,.841,72,1210),.029,-8.53,gainshape=[(0,-6),(.029,0),(.324,-4),(.397,-10)])
    m.add(charging(.35,123,1.01,.126,'ignite',.09),.026,-16.47)
    m.add(p(1104,3,.273,.769,285,4390),.061,-12.7,.077)
    m.add(fade(rt(1486,7.94,.612,.926,126,5130),.108,.318),.071,-12.7)
    m.add(rt(3224,12.61,.653,1.219,47,951),.024,-11.86,gainshape=[(0,-9),(.068,-3),(.24,0),(.397,-7),(.62,-27)])
    m.add(room(m.y[:N(.417)],'shell',899,.54),.001,-11.7)
    m.y=eq(m.y,(185,1.28),(613,-2.3),(4180,-1.06))
    emit('JetBoost',m,'舱外服加力，双喷口先后增压，承力架回弹','04',.41,-16.34,-4.72,'加力起始，若同时启动普通推力，以加力优先。持续用 JetBed。',low=37,high=7050,exit=.15,side=.88)
    reset()
    d=1.473;m=Bus(d)
    # Suit's ranging transducer and a precessing induction whine. Only the sensor image crosses the head.
    t=T(d);p0=np.tanh((t-.542)/.205)
    env0=np.exp(-np.abs(t-.552)/.32)
    f=374-177*p0-3.2*np.sin(2*np.pi*8.66*t)
    ph=np.cumsum(f)*2*np.pi/SR
    pic=(np.sin(ph)+.39*np.sin(ph*2.51+.072)+.14*np.sin(ph*4+.16))
    m.add(fade(pic*env0,.091,.161),0,-17.2,p0*.46)
    hum=rt(3225,5.482,d,.941,76,2010)
    m.add(env(hum,env0),0,-5.5,p0*.65)
    m.add(env(rt(3224,44.12,d,.71,39,713),env0),0,-8.7,-p0*.17)
    m.add(env(noise(d,'passing',198,2811),env0**1.69),0,-11.3,p0*.77)
    for j,at in enumerate((.315,.498,.686)):
        q=rt(2118,1.15+j*.82,.32,.793+.18*j,160,2850)
        m.add(fade(q,.047,.155),at,-14.6,(-.56,.07,.53)[j])
        m.add(resonance(.133,[995-j*135,1710-j*223,2530],.043,25+j),at+.021,-19.76,(-.49,.11,.34)[j])
        m.add(pulse(.244,73+j*5,70,.036,.067,.011,harm=.17),at+.073,-9.-1.5*j,(-.41,.06,.31)[j])
    m.add(room(m.y[:N(.874)],'shell',410,.57),0,-16.8)
    m.y=eq(m.y,(281,-1.41),(1220,.88))
    emit('FleetPass',m,'编队贴身掠过，头盔测距换能器由近至远扫过','04',.275,-18.75,-5.48,'整队至多一次。同方向冷却至少 1.2 秒，非伤害，不叠 FlyV。',low=36,high=4520,entry=.088,exit=.204,side=.89)
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    for material in ('Snow','Deck'):
        for run in (False,True):
            for j in range(5):footsteps(material,j,run)
    boost()
