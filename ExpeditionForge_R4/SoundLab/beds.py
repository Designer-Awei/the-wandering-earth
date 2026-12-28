"""Continuous machine, environment and suit stems. Pitch and player load are driven by UE.
Folds are phase-searched on real material, then matched with equal-power or correlated crossfades.
No loop starts or ends with silence. The first and last sample are adjacent in the recording.
"""
from bench import *
from gallery import rt
from ordnance import p
OUT=None
def field(k,start,d,rate,lo,hi,cross=.32,lock=False,ch=None,safe=True):
    n=N(d);extra=N(cross);slack=N(.029 if lock else .005)
    x=raw(k,t=start,dur=d+cross+.124,ratio=rate,ch=ch)
    if len(x)<n+extra+N(.103):
        if safe:raise ValueError((k,start,d,rate,len(x)/SR))
    x=band(x,lo,hi)[N(.044):]
    # Search within roughly one rotation. Balance phase cancellation against small pitch changes.
    mid=mono(x);y=band(mid,36,342) if lock else mid
    z=y[n-slack:n+extra+slack];probe=y[:extra]
    assert len(z)==extra+2*slack,(k,len(z),extra+2*slack)
    dots=sig.correlate(z,probe,mode='valid',method='fft')
    power=np.r_[0.,np.cumsum(z*z)]
    weights=np.sqrt(abs(power[extra:]-power[:-extra])*np.sum(probe*probe)+1e-8)
    corr=np.clip(dots/weights,-.999,.999)
    i=np.argmax(corr-np.abs(np.arange(len(corr))-slack)/max(1,slack)*.009)
    shift=i-slack
    m=int(n+shift)
    # Sum-of-power correction avoids +3dB when folding a coherent engine or fan harmonic.
    a=x[m:m+extra];b=x[:extra]
    q=np.linspace(0,np.pi/2,extra)
    r=np.clip(np.sum(a*b)/(np.sqrt(np.sum(a*a)*np.sum(b*b))+1e-9),-.5,.998)
    w0,w1=np.cos(q),np.sin(q)
    folded=env(env(a,w0)+env(b,w1),1/np.sqrt(1+2*r*w0*w1))
    out=np.concatenate([x[extra:m],folded])
    if shift:
        g=N(.046);tmp=np.concatenate([out[-g:],out,out[:g]])
        tmp=soxr.resample(tmp,m,n)
        idx=round(g*n/m);out=tmp[idx:idx+n]
    assert len(out)==n
    return out
def diffuse(d,seed,low,high):
    x=noise(d+.376,seed,low,high,2)
    return loopfold(x,N(d))
def mover(y,cycles,extent=.34,phase=0):
    t=np.arange(len(y))/len(y)
    return env(y,1+extent*np.sin(2*np.pi*cycles*t+phase))
def steady(d,base,harmonics,detune=0):
    n=N(d);t=np.arange(n,dtype=np.float64)/n
    y=np.zeros_like(t)
    for j,vol in enumerate(harmonics):
        cycles=round(d*base*(j+1))
        ph=2*np.pi*cycles*t+.77*j+detune*(1+j*.04)*np.sin(2*np.pi*t)+.086*np.sin(2*np.pi*t*3)
        y+=amp(vol)*np.sin(ph)
    return y
def vehicle():
    reset()
    tag='HaulerBed';d=7.8;m=Bus(d)
    # Diesel crank runs at 57 Hz in the recording. The in-game load ramps from about 44 to 97 Hz.
    y=field(1443,13.717,d,1.,34,3720,.379,True)
    m.add(eq(y,(109,1.64,1.1),(358,-1.9),(1050,-3.31),(2350,-2.1)),0,-8.8,None,'rms')
    m.add(field(967,5.412,d,.858,33,294,.36,True),0,-15.3,None,'rms')
    m.add(field(1146,14.084,d,.907,290,1820,.411,False),0,-27.4,.072,'rms')
    m.add(field(2435,.811,d,.893,145,2004,.461,True),0,-27.3,-.038,'rms')
    m.add(steady(d,57,[-.5,-5.3,-13.2,-19.4,-17.6],.17),0,-21.8,None,'rms')
    m.add(mover(diffuse(d,tag,138,1600),3,.108),0,-32,None,'rms')
    m.add(field(1714,54.056,d,1.12,54,2100,.57),0,-26.6,None,'rms')
    done(tag,m.y,'重卡发动机、排气与车内隔振','01',.20,-13.35,-2.6,'驾驶 .121–.266，音高 .76–1.71 随油门与速度升高。',.74)
    reset()
    tag='RumbleBed';d=5.47;m=Bus(d)
    m.add(field(1287,2.44,d,.619,53,768,.386),0,-11.8,None,'rms')
    m.add(field(1284,3.704,d,.837,102,2068,.347),0,-16.7,.024,'rms')
    m.add(field(3216,7.949,d,.73,375,4050,.433),0,-22.6,None,'rms')
    m.add(field(3363,5.473,d,.687,216,3564,.355),0,-26.6,None,'rms')
    m.add(field(1714,35.86,d,.944,48,249,.355),0,-18.6,None,'rms')
    for at,v in [(.578,.12),(1.12,-.34),(2.84,.13),(3.661,.26),(4.54,-.43)]:
        m.add(pulse(.167,58,58,.009,.044,.002,harm=.34),at,-13.,v)
        m.add(p(1104,3,.158,.645,226,1760),at+.017,-19.1,v)
    done(tag,m.y,'冰面滚动、砂砾敲底和雪阻','01',.12,-16.1,-4.42,'仅轮胎滚动时淡入，跟随轨迹滑移与实际车速。',.77)
    reset()
    tag='WhiteoutBed';d=14.32;m=Bus(d)
    m.add(field(1714,6.872,d,1.02,66,6780,.861),0,-13.3,None,'rms')
    m.add(field(146,30.044,d,.916,55,5460,.708),0,-17.1,-.36,'rms')
    m.add(field(146,10.536,d,1.047,89,7720,.91),0,-18.7,.57,'rms')
    w=field(155,12.214,d,1.07,135,1360,1.06)
    m.add(mover(w,3,.196),0,-22.5,.094,'rms')
    m.add(mover(diffuse(d,tag,1100,7510),4,.28),0,-31,None,'rms')
    for j,at in enumerate([1.496,4.376,8.68,11.93]):
        m.add(fade(rt(3363,4.7+j*1.84,.82,.53,830,4690),.238,.317),at,-21.1,.54 if j%2 else -.52)
    y=cycleproc(m.y,lambda z:eq(z,(155,-1.85),(848,-.94),(4730,-1.23)))
    done(tag,y,'雪暴拍击、风压穿过驾驶室夹层','01',.267,-17.34,-3.56,'窗外 .409、车内 .267，并由挡风与阵风系数驱动。',.91)
def setting():
    reset()
    tag='Hangar';d=15.7;m=Bus(d)
    # Factory room tone is grounded in fans and lower-frequency ventilation. Distant details are not an alarm.
    m.add(field(3598,12.369,d,.721,72,2420,.407,True),0,-18.4,None,'rms')
    m.add(field(1032,.184,d,.764,44,1600,.531,True),0,-15.2,None,'rms')
    m.add(field(1714,43.41,d,.92,136,4660,.679),0,-17.81,None,'rms')
    m.add(field(2435,.41,d,.645,196,3021,.56,True),0,-20.1,.13,'rms')
    m.add(mover(diffuse(d,tag,66,414),2,.144),0,-23,None,'rms')
    for i,(at,layer,pan0) in enumerate([(2.144,359,-.59),(6.637,1133,.34),(10.821,53,.51),(13.592,1490,-.09)]):
        x=p(layer,1,.794,.61,178,2807)
        m.add(room(band(x,0,1620),'shaft',551+i),at,-23.79 if i==0 else -18.37,pan0)
        m.add(x,at-.008,-30.,pan0*.73)
    y=cycleproc(m.y,lambda z:eq(z,(219,-2.53,1.94),(785,-.92)))
    done(tag,y,'基站与走廊底噪，风管、厂房远处的吊具与泄压','02–07',.112,-16.94,-3.8,'非舱外的常驻空间底，叙事段由 UE 自动避让。',.915)
    reset()
    tag='Pressure';d=17.18;m=Bus(d)
    # Breath is heard at the suit mic; no atmospheric field sound reaches the listener.
    m.add(field(1032,2.574,d,.812,37,548,.616,True),0,-17.6,None,'rms')
    m.add(field(1486,.593,d,.962,209,2040,.487),0,-29.3,.041,'rms')
    m.add(mover(diffuse(d,tag,64,614),3,.139),0,-18.7,None,'rms')
    m.add(field(3598,29.811,d,.576,65,416,.655,True),0,-25.1,None,'rms')
    m.add(mover(steady(d,55.73,[-3.,-7.,-13.2,-18.1],.515),4,.11),0,-20.7,None,'rms')
    for i,at in enumerate([.861,4.99,9.272,13.538]):
        f=rt(2195,3.516+(i%2)*.09,1.654,.816+(i%3)*.06,175,2780)
        m.add(fade(f,.16,.37),at,-12.25-.48*i,.04)
        m.add(fade(rt(1486,7.005+i,1.163,.79,633,2480),.195,.615),at+1.273,-15.74,-.03)
    for t,j in [(3.04,3),(7.464,1),(15.78,4)]:m.add(p(1104,j,.165,.521,201,2921),t,-21.,.123)
    y=cycleproc(m.y,lambda z:eq(z,(132,-1.7),(778,-1.07),(3120,-1.32)))
    done(tag,y,'舱外服微正压、循环风机与有间歇的呼吸','04',.142,-18.91,-5.26,'第一人称压力服常驻，战斗时另开 FightBed，禁止加厂房外响。',.49)
    reset()
    tag='AscentBed';d=7.77;m=Bus(d)
    m.add(field(1711,6.132,d,1.046,43,1390,.657),0,-17.25,None,'rms')
    m.add(field(1133,10.125,d,.496,131,1340,.428),0,-27.73,None,'rms')
    m.add(field(3598,3.363,d,.654,69,641,.534,True),0,-24.47,None,'rms')
    m.add(field(1032,2.181,d,1.103,41,867,.378,True),0,-13.4,None,'rms')
    m.add(field(1714,16.157,d,.867,62,3142,.411),0,-15.53,None,'rms')
    m.add(mover(diffuse(d,tag,76,411),3,.156),0,-18.1,None,'rms')
    m.add(mover(steady(d,54.5,[-1.,-7.,-8.4,-12.7,-19.2,-24.1],.85),2,.17),0,-18.2,None,'rms')
    m.add(mover(steady(d,71,[-.3,-11.6,-19.,-24.5],.27),3,.095),0,-22.44,None,'rms')
    for i,at in enumerate((.7,2.313,3.927,5.539,7.162)):
        m.add(pulse(.151,65,71,.021,.042),at,-14.3,(-1)**i*.18)
        m.add(p(3062,i%4,.218,.622,84,1430),at+.039,-22.2,(-1)**i*.2)
    done(tag,m.y,'电梯卷扬、升降导向轮、轨接缝和舱架振动','03/05',.298,-14.63,-3.94,'升空与下行共用，随载荷和距离调音高。',.87)
    reset()
    tag='ReactorBed';d=10.28;m=Bus(d)
    m.add(field(967,14.503,d,1.248,37,716,.576,True),0,-14.38,None,'rms')
    m.add(field(3598,14.73,d,.713,62,1874,.553,True),0,-16.7,None,'rms')
    m.add(field(2118,.548,d,.739,86,2250,.399,True),0,-22.04,.17,'rms')
    m.add(field(1714,34.155,d,.728,58,978,.817),0,-14.17,None,'rms')
    m.add(mover(diffuse(d,tag,38,190),4,.23),0,-16.37,None,'rms')
    m.add(mover(steady(d,64,[-.4,-8,-14.73,-17.23],.77),2,.196),0,-22.9,None,'rms')
    y=cycleproc(m.y,lambda z:eq(z,(217,-1.77),(459,-1.2)))
    done(tag,y,'发动机平台，变压器、水冷循环和深层振动','07',.237,-15.63,-4.01,'预热前 .047，起动 .237，稳定 .079。',.857)
def motion():
    reset()
    tag='Rail';d=7.42;m=Bus(d)
    for n,t,speed,a,b,g in [(1287,4.343,.64,105,2004,-15.4),(140,7.711,.51,215,2107,-19.6),(1714,44.365,.716,59,1390,-16.6),(1133,11.472,.522,151,1860,-21.41)]:
        m.add(field(n,t,d,speed,a,b,.451),0,g,None,'rms')
    m.add(mover(diffuse(d,tag,90,880),3,.16),0,-18.2,None,'rms')
    done(tag,m.y,'室内移动，旋转机械和走廊回声移动','02',.15,-17.53,-4.96,'由移动速度淡入，停下时无多余脚步。',.83)
    reset()
    tag='Vector';d=4.61;m=Bus(d)
    m.add(field(1134,3.42,d,.69,194,2650),0,-19,None,'rms')
    m.add(field(1032,5.419,d,1.46,46,958,.314,True),0,-13,None,'rms')
    m.add(field(2118,.75,d,.753,99,1810,.32,True),0,-22,None,'rms')
    m.add(mover(diffuse(d,tag,70,719),2,.22),0,-21,None,'rms')
    done(tag,m.y,'姿态系统，电枢和齿轮低速运转','04',.116,-17.6,-5.11,'兼容旧 Vector 路径。',.74)
    reset()
    tag='JetBed';d=6.21;m=Bus(d)
    m.add(field(1486,1.079,d,.865,119,5300,.48),0,-20.78,None,'rms')
    m.add(field(1714,53.56,d,.911,60,3100,.523),0,-14.94,None,'rms')
    m.add(field(3598,23.68,d,.745,58,947,.452,True),0,-18.4,None,'rms')
    m.add(mover(diffuse(d,tag,182,4390),3,.146),0,-22.56,None,'rms')
    m.add(mover(steady(d,89,[-2.1,-9.2,-19.25],.431),5,.066),0,-21.2,None,'rms')
    done(tag,m.y,'舱外姿态喷口，压力管线和阀体传导','04',.247,-16.77,-4.67,'随推力连续变化。与 On / Off / Brake 短音分开。',.61)
def done(tag,y,title,scene,gain,lu,limit,notes,spread=.88):
    y=cycleproc(width(y,spread),lambda z:band(z,31,12830),.14)
    y=clip(y,lu,limit,.31,loop=True)
    # Seam check uses normalized sample delta and the adjacent derivative, independent of absolute loudness.
    slope=np.abs(np.diff(y,axis=0)).ravel()
    ratio=float(np.max(abs(y[0]-y[-1]))/max(1e-6,np.quantile(slope,.999)))
    print('SEAM',tag,round(ratio,3),flush=True)
    if ratio>1.45:raise ValueError(('loop seam',tag,ratio))
    publish(tag,y,title,scene,'loop',gain,notes,out=OUT)
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    for task in [vehicle,setting,motion]:
        if not sys.argv[1:]or task.__name__ in sys.argv or 'all' in sys.argv:task()
