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

