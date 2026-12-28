"""Impact vocabulary. Metal, ice, glass and tether recordings under an original helmet confirmation.
Distinct envelopes for a valid contact, armour failure, hard shutdown and energy deflection.
"""
from bench import *
from gallery import one,rt
from ordnance import p
OUT=None
def commit(k,x,description,space,volume,target=-16.,ceil=-3.,type='oneshot',notes='',mix=.68):
    if k in OLD: assert abs(duration(k)-len(x)/SR)<.000023,k
    y=clip(x,target,ceil,mix)
    return publish(k,y,description,'04' if space else '02',type,volume,notes,out=OUT)
def split(click,d,a,delay,frequency,bend,scale=.83,second=.5):
    # An impact impulse excites two short metal modes with a falling partial. It should not sound like a UI beep.
    t=T(d);f=2*np.pi*(frequency*t+bend*.014*(1-np.exp(-t/.014)))
    u=np.sin(f)+.44*np.sin(f*1.487+.22)+.16*np.sin(f*2.351+.47)
    u=fade(u*np.exp(-t/a),.00041,min(.021,d*.22))
    v=click[:min(len(click),N(d))]; v=level(v,-4)
    u=level(u,-4.2)
    y=Bus(d,1);y.mix(v,0,db(max(.02,scale)));y.mix(u,delay,db(max(.02,second)))
    return y.y
def contact(j,v):
    reset()
    tag='Vac' if v else ''
    key='D17Contact'+str(j)+tag
    d=duration(key); r=(1.,1.024,.97)[j]
    m=Bus(d,1)
    start=[.024,.027,.021][j] if not v else [.021,.023,.019][j]
    # The shot itself owns the first 20 ms. Confirmation then occupies the gap before the next shot.
    f=p(1299,j,.051,1.31*r,610,12480)
    b=p([2205,2206,2205][j],j,.079,1.18*r,405,7640)
    c=p([1771,1773,1776][j],0,.082,1.25*r,1860,10880)
    plate=split(c,.079,.019,.0011,1320 if v else 1470,211*r,.67,.45)
    m.add(f,start,-3.9)
    m.add(b,start+.005,-5.1)
    m.add(pulse(.096,122*r,284,.009,.023,.0007,harm=.31),start+.0015,-3.4)
    m.add(plate,start+.008,-2.65)
    m.add(resonance(.08,[2539*r,3820,5260],.012,'hit'+key),start+.023,-9.1)
    # Dry insulator fracture and a tactile flex close the sound without another attack.
    m.add(p(1104,1+j,.064,1.817,555,8170),start+.021,-14.8)
    m.add(p(1987,j,.046,1.51*r,1250,9720),start+.028,-8.6)
    if not v:m.add(room(m.y[:N(.084)],'glass',10+j),0,-19)
    else:m.add(room(m.y[:N(.084)],'shell',10+j),0,-16.5)
    x=eq(m.shape(.001,.027,89,9030 if v else 12350),(587,-1.1),(2060,1.28,.84))
    commit(key,x,'有效命中，陶瓷碎裂与头盔触点 '+str(j+1),v,.566 if v else .477,-18.85 if v else -18.2,-4.15 if v else -3.53,notes='伤害判定当帧触发，内部错开枪口 19–27 毫秒。连中由游戏逐发抬升音高。')
def fracture(v,variant=0):
    reset()
    n=variant
    root='D17Tear'+('Vac' if v else '')
    key='D17Tear'+('' if n==0 else str(n+1))+('Vac' if v else '')
    m=Bus(duration(root),1)
    t=(.023,.028,.021)[n]
    # A fast dry composite tear, then frayed cloth and a lower energy rattle. Delay per impact is staggered.
    m.add(p((2206,2205,2206)[n],(1,0,2)[n],.119,(1.13,.816,.92)[n],245,7140),t,-3.8)
    m.add(p(1299,(0,3,1)[n],.101,(.69,.83,.945)[n],117,8710),t+.009,-4.3)
    m.add(p((387,148,1773)[n],(0,3,0)[n],.149,(.69,.75,1.014)[n],1310,7310),t+.011,-11.7 if not v else -15.)
    m.add(pulse(.157,(98,128,89)[n],(269,248,222)[n],.011,.037,.0014,harm=.36),t+.005,-4.4)
    # Solo transients have separate resonating structures, not repetitions of the same glass sample.
    modes=[[849,1375,1986],[748,907,1779],[985,1298,1743]][n]
    if v:modes=[x*.813 for x in modes]
    m.add(resonance(.121,modes,.025,971+n),t+.022,-9.2 if not v else -10.3)
    m.add(p(952,(2,0,4)[n],.118,1.08+.072*n,528,5790),t+.042,-13.8)
    m.add(p((148,1776,2205)[n],(2,0,4)[n],.117,.726,732,7250),t+.061,-15.7)
    m.add(pulse(.124,141+n*28,266,.021,.035,phase=1.21),t+.047,-11.5)
    m.add(room(m.y[:N(.14)],'shell'if v else 'cargo',719+n),.007,-16.5)
    m.add(p(1104,n+1,.148,.864,278,4480),t+.036,-11.5)
    x=eq(m.shape(.001,.052,59,4880 if v else 7420),(1320,.7),(3420,-2.37,1.1),(5700,-1.55,1.01))
    x=ramp(x,[(0,0),(.076,0),(.112,-8.1),(.163,-10),(.3,-13)])
    commit(key,x,'防护破裂，'+('陶瓷板爆裂','隔热层开裂','锁扣断裂')[n],v,.652 if v else .61,-17.46 if v else -17.57,-4.39,notes='破甲时三选一，不叠普通命中。')
def drop(v,variant=0):
    reset()
    n=variant
    root='D17Off'+('Vac'if v else '')
    key='D17Off'+(''if n==0 else str(n+1))+('Vac' if v else '')
    m=Bus(duration(root),1)
    # Terminal body response. A secondary low thump follows the crack. Confirmation comes from a
    # short, clean local receiver pulse in both atmospheres, never from open-air sound in vacuum.
    a=(.025,.019,.022)[n]
    m.add(p((2205,1299,2206)[n],(1,2,0)[n],.091,(.864,.936,.775)[n],167,7530),a,-3.5)
    m.add(p((3062,3063,3061)[n],(1,0,2)[n],.099,(.78,.906,.704)[n],78,4510),a+.008,-4.5)
    m.add(p((148,387,1773)[n],(0,1,3)[n],.126,(.623,.82,.826)[n],854,6180),a+.006,-13.6 if v else -11.8)
    m.add(pulse(.21,78+n*7,138,.017,.044,.0013,phase=.08*n,harm=.37),a+.002,-4.2)
    m.add(pulse(.154,146+19*n,327,.007,.024,.0009,phase=.29),a+.004,-4.6)
    m.add(p((1776,1771,53)[n],(0,1,1)[n],.173,.651+n*.062,339,6290),a+.018,-12.4 if not v else -16.3)
    m.add(p(1092,(1,0,3)[n],.118,.928+n*.067,150,5340),a+.038,-9.4)
    m.add(p(1104,(1,3,4)[n],.157,.88,180,3590),a+.046,-11.8)
    if v:
        m.add(room(m.y[:N(.134)],'shell',531+n),.008,-12.8)
        m.add(resonance(.176,[198,328,465],.041,41+n),a+.026,-10.4)
    else:
        m.add(room(m.y[:N(.157)],'cargo',531+n),.012,-12.5)
        m.add(p(387,2+n,.133,.61+n*.07,1610,6220),a+.09,-20.5)
    material=eq(m.shape(.001,.092,46,4470 if v else 7240),(329,-1.3),(2980,-2.1),(5850,-2.65))
    material=ramp(material,[(0,0),(.082,0),(.103,-3.6),(.162,-4.8),(.235,-3.1)])
    m.y=level(material,-2.5)
    # The attack and this low event are 65–88 ms apart. Use a soft crest to leave room for the next projectile.
    m.add(pulse(.209,(64,58,69)[n],(37,51,33)[n],.022,.059,.0054,phase=.3*n,harm=.46),a+(.065,.078,.069)[n],-10.6)
    m.add(p(1836,0,.205,.674+.044*n,53,664),a+.074,-15.7)
    # A clear receiver note with a quiet leading partial. Restrained harmonic content keeps it distinct from metal.
    t=T(.169)
    hz=(1138,1064,1188)[n]*(.938 if v else 1.)
    p0=2*np.pi*(hz*t-62*.014*(1-np.exp(-t/.014)))
    note=np.sin(p0)+.17*np.sin(p0*1.498+.24)+.069*np.sin(2*p0+.11)
    note*=np.exp(-t/.063)
    m.add(fade(note,.0042,.051),a+(.071,.079,.064)[n],-12.5 if v else -12.1)
    m.add(resonance(.088,[hz*.746,hz*1.127],.034,'latch'+key),a+.037,-15.8)
    m.add(resonance(.274,[179,249,557],.079,438+n),a+.099,-20.5)
    y=m.shape(.001,.089,38,7690)
    commit(key,y,'失能，'+('主锁折断','肩甲失压','背架解体')[n]+'、低频回弹和头盔确认音',v,.69 if v else .677,-16.49 if v else -16.62,-4.88,notes='击倒时三选一，勿叠破甲与普通命中。')

def warn(v):
    reset()
    # Enemy ranging signal. Pulse-pair accelerates into an electrical load, unlike the achievement chime.
    key='D17Wind'+('Vac'if v else '')
    d=duration(key);m=Bus(d,1)
    m.add(p(1092,2,.167,1.18,360,6340),.003,-9.5)
    m.add(p(952,0,.327,.834,480,4180),.041,-12)
    m.add(p(134,2,.252,1.123,184,5390),.132,-11)
    for i,(pos,dur,hz) in enumerate([(.016,.051,1168),(.117,.049,1168),(.193,.049,1168)]):
        t=T(dur)
        ph=2*np.pi*(hz*t+11*t*t)
        a=np.sin(ph)+.21*np.sin(ph*2+.4)+.096*np.sin(ph*3-.2)
        m.add(fade(a,.005,.026),pos,-13.4+.67*i)
    t=T(.385);p0=2*np.pi*(245*t+413*t*t)
    m.add(fade((np.sin(p0)+.25*np.sin(1.5*p0))*t,.01,.071),.045,-25.3)
    load=rt(952,3.159,.419,.73,135,4270)
    m.add(ramp(load,[(0,-14),(.119,-10),(.33,-1),(.409,0)]),.014,-8)
    supply=rt(2118,2.77,.423,1.621,100,3580)
    m.add(ramp(supply,[(0,-17),(.178,-6),(.398,0)]),.018,-8)
    m.add(fade(noise(.246,'coil',1412,4031),.19,.026),.178,-16.8)
    m.add(p(3063,0,.108,.87,350,5640),.321,-10.5)
    m.add(room(m.y[:N(.33)],'shell'if v else 'cargo',11),.002,-15)
    y=m.shape(.003,.063,130,5360)
    commit(key,y,'敌方锁定，测距声递进，电容升压',v,.313 if v else .381,-17.2,-4.4,notes='预警。给大型单位降低音高仍能分辨节奏。',mix=.32)
def stamp(v):
    reset()
    key='D17Stamp'+('Vac'if v else '')
    m=Bus(duration(key),1)
    m.add(p(1836,0,.218,.855,56,3530),.003,-2)
    m.add(p(3062,2,.167,.70,95,3720),.027,-8.3)
    m.add(pulse(.15,72,35,.011,.031),.008,-12)
    m.add(p(1318,3,.224,.77,61,3350),.004,-4)
    m.add(p(3216,2,.16,.83,146,4140),.05,-9)
    m.add(p(359,2,.151,.79,350,7210),.071,-13)
    m.add(rt(1104,2.447,.17,.8,195,6400),.112,-15)
    m.add(room(m.y[:N(.166)],'shell'if v else 'cargo',31),.005,-14)
    commit(key,m.shape(.004,.072,50,3370 if v else 8820),'战术靴磁吸着地与护膝摆动',v,.23,-16.4,-3.85,'world')
def spark(v,j):
    reset()
    k='Spark'+('V'if v else 'D')+str(j+1)
    d=duration(k);m=Bus(d)
    a=.026+.002*j
    # Distinct materials default to steel rib / hard panel / brittle skin.
    main=[(1771,0),(1108,0),(2206,1)][j]
    secondary=[(1361,1),(1773,0),(148,1)][j]
    m.add(p(*main,d*.64,[.95,1.17,1.28][j],380,9600),a,-3.8)
    m.add(p(*secondary,d*.44,[1.27,.77,.94][j],820,9700),a+.021,-9)
    m.add(p(952,j,.081,1.135+j*.114,1920,10150),a+.015,-13)
    m.add(pulse(.093,225,566,.011,.027),a+.003,-11)
    if j==0:
        tone=pulse(.208,1270,1346,.027,.037,.0017,harm=.11)
        m.add(tone,a+.008,-13,np.linspace(-.34,.45,len(tone)))
    if j==1:m.add(rt(3216,4.655,.133,1.393,395,7140),a+.047,-10,.19)
    if j==2:m.add(p(387,1,.111,1.06,1420,9900),a+.057,-11,-.27)
    m.add(room(m.y[:N(.151)],'glass' if v else 'bay',j+103),0,-14)
    y=eq(m.shape(.003,.084,215,6300 if v else 11200),(3200,-1.5))
    commit(k,y,('桁架擦弹','覆层凹痕','脆性面板碎裂')[j],v,.22 if v else .32,-20.65 if v else -19.94,-5.1,notes='打空与打到结构表面，不含敌方命中双音。')
def generate():
    for v in (False, True):
        for i in range(3):contact(i,v)
        for j in range(3):fracture(v,j);drop(v,j)
        warn(v);stamp(v)
        for i in range(3):spark(v,i)
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    generate()
