"""Fictional orbital game turret. All cues have event-local time in seconds.
Fire = local seat shock. Impact = receiver return at game hit time. Heavy = secondary breakup.
The three remain independent so a missed shot cannot sound like a confirmed hit.
"""
from carrier import *
def crush(x,drive,split=225):
    low=band(x,0,split,2)
    hi=x-low
    return sat(level(low,-3.3),drive)*.83+sat(level(hi,-3.4),drive*1.13)*.76
def descending(d,f0,f1,tau,fall,seed,delay=.00065):
    t=T(d)
    theta=2*np.pi*(f1*t+(f0-f1)*fall*(-np.expm1(-t/fall)))
    y=np.sin(theta)+.328*np.sin(2*theta+.084)+.19*np.sin(3*theta-.24)
    y*=np.exp(-t/tau)*(1.-np.exp(-t/delay))*(1+.11*noise(d,seed,0,31))
    return fade(y,.00018,d*.21)
def scatter(bus,start,duration,seed,material,n,level0):
    """Deterministic short, irregular internal contacts loaded into the mount."""
    g=rng(str(seed)+'loose')
    for a in range(n):
        u=(a+g.uniform(.1,.91))/n
        k=material[g.integers(len(material))]
        idx=g.integers(min(6,len(MARKS[f'{k:04d}']['marks'])))
        x=hit(k,idx,g.uniform(.041,.107),g.uniform(.53,1.16),g.uniform(360,770),g.uniform(2100,5490))
        bus.add(x,start+duration*u,level0+g.uniform(-3.4,1.5)-7.7*u,float(g.uniform(-.78,.78)))
def thrust(i):
    """Near action. Individual contact pre-cursor, chamber compression, 2 elastic paths and moving mass."""
    s=[1.,.967,1.042][i];d=(1.538,1.468,1.601)[i];k='Fire'+str(i+1)
    # Sharp front delivered via contact microphone. Crop the free-field portions from each field recording.
    b=Bus(.435,1)
    b.add(hit([3062,3061,3063][i],0,.037,.97*s,680,8600),.0001,-5.6)
    b.add(hit(['C_28P','D_32P','G_31P'][i],0,.048,.84*s,760,9950),.00042,-2.7)
    b.add(hit(['N_30P','O_21P','P_30P'][i],[0,0,1][i],.067,.626*s,132,5380),.00175,-1.9)
    b.add(hit(2949,0,.074,.84*s,760,6900),.0033,-9.9)
    b.add(hit([1808,1807,1808][i],0,.153,.568/s,114,2390),.005,-3.9)
    b.add(hit(2206,[1,2,3][i],.108,.674*s,360,7300),.0095,-10.6)
    # A saturated, short elastic pulse and broadband excitation, both locked to the same pressure rise.
    t=T(.237)
    air=noise(.237,'chamber'+k,116,1873)*np.exp(-t/.033)*(-np.expm1(-t/.0023))
    air=band(air,174,1210)
    b.add(air,.0026,-4.2)
    b.add(descending(.225,554*s,102*s,.038,.008,k+'piston'),.0032,-3.1)
    b.add(modes(.227,[244*s,538,771,1203,1820],.035,k+'brace'),.006,-9.3)
    rail=crush(b.shape(.00019,.075,65,9780),1.68,456)
    rail=eq(rail,(301,-1.4),(1860,1.47),(3350,-1.13),(7100,-2.8))
    # Seat loads after the dry contact, then sheds its low-frequency energy in about 230 ms.
    body=Bus(.824,1)
    body.add(descending(.702,193*s,[44.6,42.3,46.1][i],.111,.0156,k+'block',.00236),.004,-1.)
    body.add(descending(.55,326*s,79*s,.081,.0223,k+'cross',.003),.0073,-6.7)
    t=T(.51);turb=noise(.51,k+'bore',43,281)*np.exp(-t/.114)*(1-np.exp(-t/.009))
    body.add(turb,.007,-5.7)
    body.add(hit(1806,0,.415,.46*s,38,377),.012,-7.1)
    shell=sat(level(body.shape(.00036,.198,32,830),-2.43),1.94)
    y=Bus(d)
    y.add(rail,0,-1.)
    # A compact line impulse rises above the low pulse on headphones and small stereo speakers.
    blast=Bus(.302,1)
    blast.add(hit(['D_24P','E_18P','D_24P'][i],[0,0,3][i],.109,.74*s,1300,9860),.0001,-14.8,kind='short')
    blast.add(hit('P_30P',i,.091,.96*s,845,6480),.0011,-13.5,kind='short')
    blast.add(hit('D_32P',i%2,.14,.773*s,224,4210),.0007,-9.,kind='short')
    blast.add(hit('C_28P',i,.129,.692*s,105,1840),.0003,-10.6,kind='short')
    w=sat(level(blast.shape(.00021,.039,84,9210),-3.5,'short'),1.35)
    y.add(w,0,-2.44)
    y.add(radiation(w,k+'blast',1.32,.83),.004,-9.4)
    t=T(.421)
    fragments=env(noise(.421,'fissure'+k,179,1894,2), np.exp(-t/.112)*(-np.expm1(-t/.013)))
    y.add(width(fragments,.67),.017,-6.8)
    y.add(shell,.0002,-1.95)
    y.add(radiation(rail,'beam'+k,1.1,.8),.0009,-8.7)
    y.add(modes(.641,[84.2,148.1,217.6,309,542,1331],.141,k+'retainer'),.018,-10.4)
    y.add(hit(1776,0,.269,.385*s,136,3640),.026,-20.1,-.17)
    # The translation stop is a damped knock, not a second muzzle report.
    at=[.067,.076,.071][i]
    y.add(hit([1108,3063,1092][i],0,.128,.721*s,153,3140),at,-13.6,.11)
    y.add(descending(.235,263,70*s,.042,.018,k+'stop',.002),at+.003,-12.)
    y.add(hit(1134,[3,6,7][i],.16,.792*s,353,3860),at+.012,-18.6,.21)
    y.add(hit(1773,[0,1,2][i],.17,.44,260,3490),at+.032,-26.8,-.23)
    scatter(y,.094,.352,k,[1355,1108,2206,3063,1824],8,-26.3)
    # Recoil sinks into the frame. A coherent low end survives mono headphone and speaker downmix.
    y.add(rec(3224,9.5+4.71*i,d-.098,.56*s,43,872,.022,.288),.061,-19.2,
          gainshape=[(0,-2),(.065,0),(.32,-7),(.78,-13),(1.42,-28)])
    t=T(d-.055)
    cloud=noise(d-.055,k+'case',91,690,2)
    cloud=env(cloud,(1-np.exp(-t/.032))*np.exp(-t/.275))
    y.add(width(cloud,.58),.045,-12.7)
    y.add(modes(d-.128,[54.1,96.7,128.5,231.5,341.,493.,667.],.328,k+'boom',.28),.084,-20.)
    y.add(radiation(y.y[:N(.24)],k+'pilot',1.86,.74),.017,-13.8)
    y.add(rec(1490,.03,.632,.57*s,341,4810,.022,.227),.106,-22.7,.32)
    y.add(rec(2359,2.364+.158*i,.231,.622*s,243,2230,.011,.109),.188,-21.5,-.35)
    x=y.shape(.00016,.25,28,9530)
    # Preserve attack while carrying a 100–180 Hz translation cue for smaller systems.
    x=eq(x,(46,1.9,.82),(122,1.66,.85),(282,-2.1),(824,1.4),(1520,1.1),(3000,-1.56),(5150,-1.88))
    x=sat(level(x,-2.9),1.58)
    x=ramp(x,[(0,0),(.009,0),(.073,.82),(.212,.05),(.47,-2.1),(.85,-3.),(d-.17,-7.4)])
    return x
def fire(i):
    x=thrust(i)
    return emit('Fire'+str(i+1),x,'座架传导的出膛冲击、制退器和桁架尾振，变化 '+str(i+1),
       'muzzle',.805,'在出膛帧按发次轮换，仅触发一种。即使落空也播放。',-14.04,-3.44,
       priority=5,colour=.61,note='电台在说话时降到原增益的 0.62。保持音高 1，最多在 0.985–1.015 间浮动。',
       anchor='launch',offset=0.,voice_scale=.62)
def impact(i):
    # Decoder opens on receipt of valid hit telemetry. No atmospheric delay is baked into the attack.
    k='Impact'+str(i+1);s=[.95,1.09][i];d=[1.088,1.162][i]
    y=Bus(d)
    y.add(hit([1092,3063][i],0,.076,1.23*s,760,4620),.00033,-7.8)
    y.add(hit(2205,[2,4][i],.136,.748*s,568,4890),.003,-4.9)
    y.add(modes(.112,[1170*s,1672*s,2054],.027,k+'ack'),.011,-9.1)
    y.add(hit([1807,1808][i],0,.273,.442*s,48,1240),.016,-2.9)
    y.add(descending(.378,228*s,63*s,.089,.027,k+'body',.0051),.015,-3.65)
    y.add(hit(1771,0,.378,.48*s,157,2030),.039,-19.6,-.08)
    # Delayed monitor return: a low, ragged bloom under a brief high fracture.
    time=T(.406)
    surge=noise(.406,k+'shock',74,690)*(1.-np.exp(-time/.007))*np.exp(-time/.115)
    y.add(surge,.017,-4.8)
    y.add(hit('C_27P',3+i,.158,.571*s,135,1910),.022,-5.8)
    y.add(hit(2206,i+1,.224,.48*s,533,3150),.037,-10.)
    y.add(rec(3598,39.+i,.679,.631,60,617,.035,.181),.082,-14.,
          gainshape=[(0,0),(.056,1),(.256,-1.2),(.677,-15.)])
    y.add(hit(1806,0,.427,.63*s,46,832),.042,-6.6)
    y.add(modes(.56,[145,239,348,507],.112,k+'panel'),.052,-15.1)
    y.add(hit(1773,1,.159,.49,218,2310),.127,-25.9,.17)
    y.add(rec(2206,.07,.448,.52*s,420,2880,.016,.18),.101,-16.5,-.24)
    y.add(radiation(y.y[:N(.225)],k,1.93,.81),.007,-10.2)
    scatter(y,.173,.36,k,[2205,2206,1367],6,-21.)
    y.add(rec(3225,23.1+i,d-.22,.535,43,668,.071,.34),.101,-17.4,
          gainshape=[(0,0),(.064,.1),(.391,-3.4),(.773,-12.7)])
    x=eq(y.shape(.00029,.169,37,6160),(184,-.6),(695,1.5),(2310,1.14),(3304,-1.5))
    x=sat(level(x,-2.4),1.58)
    return emit(k,x,'远端装甲命中，接收器短确认与钝冲击 '+str(i+1),'impact',.528,
       '伤害或护盾命中事件发生时触发，距出膛 0.21–0.74 秒，落空不播。',-16.8,-4.46,
       note='命中替代常规步枪反馈。与 Heavy 重叠时乘 0.76，无需另加延时。',
       priority=4,anchor='contact',offset=0.,voice_scale=.74)
def heavy_narrow():
    # Preserved alternate, see Alternates/01. The primary ship is rendered by the large-core patch.
    k='Heavy';d=4.12;y=Bus(d)
    # Loss of bus power, arc through hull, rupture of outer skin.
    y.add(hit(952,3,.142,.661,440,5400),.002,-9.3)
    y.add(hit(1776,2,.347,.36,119,2460),.023,-10.7,.19)
    y.add(rec(2118,2.27,.513,.94,263,3400,.006,.102),.011,-14.2,-.12)
    y.add(mechswell(.474,321,69,k+'fault',(1,.78,.33,.1,.07),.37),.017,-16.)
    y.add(hit(2205,2,.532,.535,538,3490,.002,.133),.083,-14.61,-.42)
    t=T(.24)
    y.add(noise(.24,k+'heat',246,2461)*(.036+.964*(t/.24)**2),.117,-16.)
    y.add(rec(1490,.025,.237,.655,169,1740,.056,.039,flip=True),.144,-12.,.16)
    # The mass-coupled lobe. Start at 393 ms after impact call and stagger collapse paths.
    for j,(at,s,g,x) in enumerate(((.393,.89,0.,-.08),(.636,.72,-6.5,.28),(1.037,1.06,-9.2,-.43))):
        m=Bus(1.26)
        m.add(hit([1808,1807,1806][j],0,.512,.54*s,32,1650),.0004,-2.2)
        m.add(descending(.723,221*s,44*s,.152,.021,k+str(j),.004),.004,-1.)
        m.add(hit(1776,[0,1,2][j],.39,.316*s,88,3150),.006,-9.4)
        m.add(hit('P_34P',j,.222,.389*s,243,2530),.007,-6.8)
        m.add(noise(.586,k+'fracture'+str(j),104,1040)*np.exp(-T(.586)/.129),.033,-7.4)
        m.add(hit(2206,j,.409,.337*s,460,3410,.001,.165),.019,-8.1)
        m.add(modes(.677,[159,288,405,590,800],.137,k+str(j)+'case',.26),.031,-7.)
        m.add(rec(3225,18+2.7*j,1.105,.5*s,37,795,.007,.36),.025,-9.,
                gainshape=[(0,.1),(.208,-2.6),(.82,-9.7)])
        m.add(radiation(m.y[:N(.397)],k+str(j)+'beam',1.54,.72),.01,-8.)
        y.add(sat(level(m.shape(.00051,.212,29,4570),-3.),1.78),at,g,x)
    scatter(y,.53,1.38,'breakup',[2205,1773,1367,1108],17,-19.8)
    y.add(rec(3224,51,.1+d-.524,.51,31,584,.22,.882),.424,-12.7,
          gainshape=[(0,-2),(.46,-1.),(1.65,-5.),(2.75,-12.6),(3.66,-26)])
    y.add(modes(2.853,[57,89,132,165,277],.715,'deep',.37),.731,-17.7)
    y.add(rec(1490,.02,1.284,.325,186,2160,.13,.43),.711,-18.,.23)
    y.add(hit(1771,1,.536,.321,119,1580,.026,.17),1.326,-22.2,-.32)
    y.add(hit(1773,0,.576,.478,167,1190,.039,.22),1.71,-19.1,.42)
    y.add(modes(1.355,[167,244,355,618],.221,'after'),1.78,-23.)
    y.add(rec(2118,3,.499,.701,141,980,.14,.31),2.257,-32.)
    x=eq(y.shape(.0004,.325,30,5890),(118,1.01),(277,-1.9),(1570,.85),(3870,-1.32))
    x=ramp(x,[(0,-1),(.248,-2),(.39,0),(.95,0),(1.51,-1.2),(2.11,-1.82),(3.4,-3.1)])
    # The alternate is read-only. A caller can audition its reconstructed PCM without changing
    # the approved long heavy cue, its manifest, or source accounting for later renders.
    result=shape(x,-16.34,-4.11,colour=.69)
    used.clear()
    return result
def extent(seed,d,scale,peak_hz,spread=.62):
    """Broadband loss through fused compartments, not an atmospheric hall IR."""
    g=rng(seed)
    # Independent bands arrive at the receiver after contact with each part of the truss.
    t=T(d);b=Bus(d)
    events=[(900,6900,.002,.029,.163,-8.6),(328,1750,.004,.021,.425,-4.6),
            (150,540,.014,.097,.689,-2.8),(peak_hz,170,.016,.051,.738,-1.3),
            (32,78,.024,.061,.913,-3.3)]
    for i,(lo,hi,lag,attack,decay,gain)in enumerate(events):
        w=noise(d,seed+'-band'+str(i),lo,hi,2)
        # Coherent pressure through the seat, widening with the high-frequency fragments only.
        w=width(w,spread*(1.14 if i<2 else .45 if i<3 else .09))
        warp=1+.174*noise(d,seed+'-interruption'+str(i),0,18)
        e=warp*(1.-np.exp(-t/(attack*scale)))*np.exp(-t/(decay*scale))
        b.add(env(w,e),lag*scale,gain)
    # Granular distortion follows the bright contact area then decays into a low return.
    m=rec(3224,24+g.uniform(0,11),d,.619,43,962,.003,.19,side=None)
    b.add(m,.086,-9.2,gainshape=[(0,-6.8),(.157,.1),(.485,-1.7),(1.246,-11.1),(2.21,-24.6)])
    n=rec(3598,27+g.uniform(0,13),d,.461,50,731,.093,.25,side=None)
    b.add(n,.023,-8.1,gainshape=[(0,.0),(.19,.7),(.635,-1.3),(1.437,-14.9),(2.66,-24.2)])
    return b.shape(.00024,.39,29,6570)

def primary(j):
    """Offset shock fronts excite different frequencies of the breakup."""
    seed='lead'+str(j);rate=(.95,.75,1.11)[j]
    y=Bus(.953,2)
    y.add(hit(['C_28P','N_30P','D_32P'][j],0,.277,.494*rate,94,3260),.00043,-12.1,kind='short')
    y.add(hit(['P_30P','D_24P','E_18P'][j],j%2,.123,.554*rate,763,7100),.001,-16.6,kind='short')
    y.add(hit(2205,[2,4,6][j],.367,.452*rate,672,6730),.0026,-8.1)
    y.add(hit([1808,1806,1807][j],0,.565,.439*rate,39,1265),.013,-4.2)
    y.add(modes(.49,[86,128,213,365,492,734],.129,seed+'metal',.25),.011,-9.5)
    y.add(descending(.614,163*rate,53,.144,.024,seed+'centre',.0028),.003,-3.5)
    y.add(descending(.777,91*rate,39,.203,.046,seed+'seat',.0052),.013,-3.3)
    t=T(.562)
    y.add(noise(.562,seed+'teeth',158,1515)*np.exp(-t/.139),.016,-4.35)
    y.add(noise(.562,seed+'case',64,379)*(1.-np.exp(-t/.0034))*np.exp(-t/.187),.006,-3.5)
    blast=level(y.shape(.00021,.109,28,6990),-2.97,'short')
    return sat(blast,1.74)
def heavy():
    k='Heavy';d=4.12;origin=.35;b=Bus(d)
    # A quiet crack moves across the receiver before the pressure peak. No bright shell pings.
    b.add(hit(2205,2,.134,.641,451,4320),.001,-13.,-.15)
    b.add(hit(2206,5,.179,.538,440,3650),.053,-14.,.16)
    b.add(rec(952,.196,.224,.68,337,2930,.017,.083),.071,-16.,-.24)
    b.add(rec(1490,.024,.208,.41,191,1690,.015,.037,flip=True),.124,-12.1,.13)
    b.add(rec(3598,9.627,.26,.547,46,760,.02,.035),.033,-11.,
        gainshape=[(0,-16),(.135,-5),(.228,-.2),(.259,-11)])
    b.add(modes(.229,[192,327,530,868],.043,'surge',.37),.141,-19.9)
    # The hull breaks 0.350 s from kill, never on the first near weapon report.
    t0=origin
    q=primary(0)
    b.add(q,t0,-2.8)
    b.add(radiation(q,'crown',2.18,.84),t0+.005,-8.53)
    b.add(primary(1),t0+.104,-7.45,.34)
    b.add(primary(2),t0+.261,-10.24,-.35)
    b.add(extent('port',3.23,1.23,59,.83),t0+.012,-2.4)
    b.add(extent('starboard',2.118,.84,65,.91),t0+.193,-6.,.19)
    # Sequential side rupture: short pressure steps instead of another metallic hit confirm.
    g=rng('Severance')
    for i,at in enumerate([.154,.239,.344,.374,.495,.573,.643,.859,1.197,1.61]):
        p=float((-1.)**i*g.uniform(.31,.82))
        rate=g.uniform(.54,.938)
        x=hit(2206 if i%2 else 2205,i%7,.253,rate,191,3110)
        b.add(x,t0+at,-11.22-at*8.64+g.uniform(-.53,.82),p)
        b.add(hit(1808 if i%2 else 1806,0,.40,rate*.68,64,1132),t0+at+.016,-11.-6.91*at,p*.56)
    # Two seconds of diminishing, aperture-limited LF. Harmonics translate to laptop speakers.
    t=T(3.402)
    floor=noise(3.402,k+'substructure',30,99)*(1.-np.exp(-t/.087))*np.exp(-t/.892)
    frame=noise(3.402,k+'support',54,190)*(1.-np.exp(-t/.17))*np.exp(-t/.901)
    lf=floor+.741*frame
    body=level(lf,-3.36,'short')
    b.add(sat(body,1.28),.429,-7.4,gainshape=[(0,-1),(.521,0),(1.635,-2.5),(2.81,-12.2),(3.38,-30)])
    b.add(modes(2.737,[46.2,63.7,83.2,112.7,158.3,237.,312.],.677,'shell-bore',.31),.538,-13.3)
    # Sparse, filtered channel reflections recede outwards with falling bandwidth.
    delayed=band(b.y[N(.35):N(1.093)],103,1920,3)
    for n,(t1,s,p,gain) in enumerate([(.773,.883,-.63,-14.7),(.934,.687,.61,-15.4),(1.267,.569,-.8,-19.1),
                                       (1.622,.529,.84,-22.6),(2.027,.497,-.54,-26.8)]):
        v=fade(pitch(delayed,s),.038,.322)
        b.add(band(v,97,1814/(1.19**n)),t1,gain,p)
    b.add(rec(3225,61.,2.37,.692,48,497,.123,.815),1.527,-23.2,
          gainshape=[(0,-3),(.28,0),(1.61,-8.1),(2.31,-22)])
    x=b.shape(.00021,.426,27,7430)
    x=eq(x,(54,1.41),(110,.86),(231,-1.),(437,.67),(1290,.71),(2480,-1.62))
    x=ramp(x,[(0,-1.1),(.269,-1.4),(.329,-3.),(.349,0.),(.76,.34),(.97,.63),(1.73,.11),(2.27,-1.13),(3.34,-3.6),(4.,-10.)])
    # Retain the lead's short crest while increasing the density of its first return.
    x=sat(level(x,-3.92),1.86)
    return emit(k,x,'主舰动力舱壳体开裂、主爆轰、分区解体与低频尾波','destruction',.684,
        '主舰或大型单位毁伤确认当帧一次。内置主爆轰 +0.350 秒。',-15.51,-3.92,
        priority=5,note='命中层乘 0.76，同一目标不叠旧 CoreBreak。电台建议从 +1.48 秒开始。',
        anchor='destruction',offset=0.,voice_scale=.64,rupture_at=.35)
if __name__=='__main__':
    for i in range(3):fire(i)
    for i in range(2):impact(i)
    heavy()

