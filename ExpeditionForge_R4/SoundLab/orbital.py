"""Orbit battle monitoring. External fire is heard through the suit's contact/range receiver.
Near misses, armour dents and generator stops have separate response envelopes.
"""
from bench import *
from ordnance import p
from gallery import one,rt
OUT=None
def commit(k,x,desc,vol,lu,cap=-4.25,note='',mode='oneshot',scene='04'):
    y=clip(x,lu,cap,.72 if mode!='loop' else .3,loop=mode=='loop')
    return publish(k,y,desc,scene,mode,vol,note,out=OUT)
def charging(d,hz,fall,decay,seed,roughness=.13):
    # Encoder monitoring a detuned motor spindle. Only the structure-borne component reaches the listener.
    t=T(d)
    f=hz*(1+fall*(1-np.exp(-t/(.31*d))))*(1+.017*np.sin(2*np.pi*11*t))
    ph=np.cumsum(f)*2*np.pi/SR
    y=np.sin(ph)+.38*np.sin(2*ph+.14)+.17*np.sin(3*ph+.751)+.09*np.sin(7*ph+.17)
    y*=1.+roughness*noise(d,seed,0,100)
    return fade(y*np.exp(-t/decay),.004,min(.1,d*.19))
def deflector():
    reset()
    # Rejected hit reflects an asymmetric sweep; no valid-hit latch note.
    m=Bus(.249)
    m.add(p(952,1,.121,.71,420,7300),.021,-6)
    m.add(p(1773,0,.14,.86,755,6330),.024,-6.1)
    m.add(charging(.149,798,-.531,.052,'facet',.197),.024,-9.1)
    m.add(resonance(.141,[452,667,903,1358],.028,74),.028,-8.7)
    m.add(p(1988,1,.071,.645,122,1090),.04,-9.3)
    m.add(room(m.y[:N(.126)],'glass',41),0,-14)
    # A second slipping ridge crosses the blocked plate after the muzzle impulse.
    t=T(.079)
    phase=2*np.pi*(1149*t+723*.026*(1-np.exp(-t/.026)))
    m.add(fade(np.sin(phase)*np.exp(-t/.032),.0014,.018),.044,-7.2)
    m.add(p(1367,0,.074,1.07,1410,6620),.053,-8.8,.08)
    x=eq(m.shape(.002,.051,182,6820),(3160,-2.1))
    x=ramp(x,[(0,0),(.083,0),(.128,-6.3),(.19,-12)])
    commit('ShieldHit',x,'舰体仍有护盾，偏转与电流回扫',.386,-17.76,-3.65,'在错误目标上只产生偏转，没有失能确认，护盾破裂后改用 CoreHit。')
    reset()
    m=Bus(.29)
    a=.022
    m.add(p(1092,2,.148,.78,135,3520),a,-3.7)
    m.add(p(1299,2,.096,.84,729,6980),a+.002,-5.8)
    m.add(pulse(.18,117,276,.013,.034,.0011,harm=.36),a+.006,-4.1)
    m.add(resonance(.098,[1347,1672,2263],.029,34),a+.014,-9.6)
    m.add(p(2205,4,.121,.79,495,6510),a+.031,-8.8)
    m.add(p(134,1,.129,1.024,475,5260),a+.05,-16.5)
    m.add(resonance(.082,[2112,2760],.017,537),.057,-8.4)
    m.add(room(m.y[:N(.111)],'shell',439),0,-13.8)
    y=ramp(m.shape(.0007,.079,74,7230),[(0,0),(.078,0),(.104,-5.1),(.18,-10)])
    commit('CoreHit',y,'反应堆有效命中，硬性内衬破损和电弧回传',.524,-17.57,-4.17,'反应堆可攻击后触发，勿与 D17Contact 同发。')
def hull():
    # The shell transient is bandwidth-limited; there is no hall reverb outside.
    for i,key in enumerate(('HullShock','ShieldBreak','CoreBreak')):
        reset()
        d=[.823,1.008,2.986][i];m=Bus(d)
        a=[.025,.031,.038][i]
        source=[2206,2205,1776][i]
        m.add(p(source,[1,1,0][i],.245,[.795,.756,.638][i],141,5280),a,-4.2)
        m.add(p(3062,(1,3,2)[i],.19,.865-.1*i,70,4630),a+.007,-4.8)
        m.add(p(1299,2+i,.149,.83-.1*i,625,7610),a+.004,-7.2)
        m.add(pulse(.226,[94,79,66][i],177,.019,.062,.0012,harm=.34),a+.006,-4.4)
        m.add(p((1807,1808,1806)[i],0,.429,.676-i*.088,43,1728),a+.032,-8.3)
        m.add(p(134,(0,2,4)[i],.284,.89,233,4300),a+.063,-13.4)
        m.add(p((1773,148,387)[i],0,.345,.752,372,4860),a+.074,-13.5)
        m.add(p(359,i+1,.227,.776,420,2500,ch=None),a+.086,-16.8,(-.22 if i!=1 else .17))
        m.add(resonance(.279,[178,327,509,967],.08,248+i),a+.081,-13.2)
        m.add(room(m.y[:N(.214)],'shell',130+i),.003,-13.8)
        # A set of small telltales decoded from the tactical uplink, differentiated from a blocked hit.
        if i==0:
            m.add(resonance(.186,[874,1322,1755],.045,81),a+.067,-10.2)
            m.add(p(1134,3,.281,.74,169,1570),.147,-18.7)
            m.add(charging(.469,252,-.683,.15,'disconnect'),.073,-12.8)
        if i==1:
            m.add(resonance(.219,[977,1554,1952],.045,149),a+.048,-11.3)
            m.add(resonance(.296,[1463,2161],.062,881),a+.107,-13.2)
            m.add(charging(.521,439,-.716,.139,'shield'),.123,-12.7)
            m.add(p(952,4,.344,.697,490,4910),.195,-15.5,.25)
            m.add(rt(2118,5.143,.531,.69,100,3350),.23,-15.9,-.1,gainshape=[(0,-9),(.08,0),(.484,-18)])
            m.add(p(1824,2,.231,.66,355,4200),.369,-17.7,-.3)
        if i==2:
            # Clamp release, current collapse, then a heavy delayed structural impact. Dialogue starts over a low tail.
            m.add(p(1092,3,.312,.654,70,3520),.136,-9.9)
            m.add(p(1771,1,.52,.521,81,2260),.174,-11.7,.38)
            m.add(charging(1.662,254,-.883,.466,'spindown',.22),.142,-11.6)
            m.add(rt(2118,1.52,1.25,.591,77,2470),.115,-12.5,-.08,gainshape=[(0,-10),(.11,-1),(.396,-5),(1.18,-21)])
            m.add(p(952,3,.57,.699,714,5200),.268,-13.1,-.31)
            m.add(p(1776,0,.413,.43,122,2720),.318,-12.1,.24)
            m.add(p(1808,0,.726,.343,36,1360),.352,-4.2)
            m.add(pulse(.598,47,101,.039,.14,.004,harm=.38),.365,-3.4)
            m.add(pulse(.513,82,207,.018,.091,.003,harm=.31),.378,-7.3)
            m.add(p(1806,0,1.126,.341,39,1110),.49,-10,-.21)
            m.add(resonance(.628,[76,126,207,363,540],.167,518),.566,-11.8)
            m.add(p(1490,0,1.321,.444,205,2750),.591,-15.7,.074)
            m.add(room(m.y[N(.302):N(.884)],'glass',927),.348,-16.5)
            m.add(rt(3598,48.314,1.98,.651,39,688),.83,-14.8,gainshape=[(0,-9),(.153,0),(1.55,-19),(1.82,-21)])
            m.add(p(3063,1,.211,.58,312,2140),1.16,-20,-.08)
            m.add(p(1988,0,.251,.55,271,2890),1.293,-22,.063)
            m.add(resonance(.382,[639,954,1268],.083,513),.902,-18.3)
        x=m.shape(.001,.18 if i==2 else .111,36,5780)
        x=eq(x,(321,-1.7),(3290,-1.5))
        x=ramp(x,[(0,0),(.095,0),(.142,-2.2),(.225,-.31),(.328,0),(.83,-1.7),(1.74,-3.6),(2.65,-8)])
        commit(key,x,['小型单位失能，夹具断裂与伺服失速','发光阵列脱落、电弧收束、节点确认','大型封锁单位失能，断电、反应堆破裂与结构余震'][i],[.427,.564,.673][i],[-16.8,-17.25,-17.06][i],[-4.47,-4.36,-4.7][i],'失能当帧播放，已含判定反馈。请勿重叠相同击杀提示。')
def enemy():
    for j in (0,1):
        reset()
        k='RaiderV'+str(j+1);m=Bus(.526+j*.048)
        a=p('O_21P' if j else 'N_30P',j,.24,.771-.08*j,95,1890)
        m.add(a,.002,-5)
        m.add(p('P_30P',j,.114,.869,840,3800),.008,-6.1)
        m.add(p(134,j+1,.112,.978+.076*j,467,5540),.004,-7)
        m.add(pulse(.241,96-j*19,207,.014,.046,.002,harm=.41),.004,-6)
        m.add(charging(.167,485+j*141,-.54,.057,'shot'+k),.011,-9.5)
        m.add(p(3063,j,.131,.791,104,1760),.066,-11)
        m.add(p(952,j,.167,.764,330,4380),.083,-17.3)
        m.add(room(m.y[:N(.264)],'shell',47+j),.005,-12.2)
        m.add(rt(1104,1.52+j*.62,.193,.66,333,1880),.104,-18)
        x=m.shape(.0008,.118,58,4790)
        commit(k,x,'外侧单位发射回传，'+('右列脉冲'if j==0 else '左列脉冲'),(.469,.382)[j],-17.2 if j==0 else -16.85,-4.47,'按 ForceRatio 缩放，在母舰上降调。')
def flyby():
    for j,k in enumerate(('FlyD','FlyV','MissilePass')):
        reset()
        d=[.336,.429,.865][j]
        m=Bus(d);center=(.078,.094,.315)[j]
        t=T(d);diff=t-center
        phase=np.tanh(diff/(.021 if j<2 else .067))
        over=np.exp(-np.abs(diff)/(.069 if j<2 else .129))
        raw0=noise(d,k,362 if j<2 else 73,9030 if j==0 else 3330)
        m.add(fade(raw0*over,.004,.064),0,-5.3,.62*phase)
        f=(1990 if j==0 else 893 if j==1 else 384)*(1.-.43*phase)
        hz=np.cumsum(f)*2*np.pi/SR
        m.add(fade((np.sin(hz)+.24*np.sin(hz*2))*over,.005,.038),0,-14.5 if j==0 else -15.1,phase*.57)
        m.add(p(2949,0,.124,.96 if j==0 else .684,411,10780 if j==0 else 3140),center-.008,-4.1)
        m.add(p(1104,j,.121,.898,222,6870),center+.024,-10.8,.19)
        m.add(pulse(.18,156 if j<2 else 87,282,.012,.033,.0017),center,-7.6)
        if j:
            m.add(p(3061,1,.118,.73,88,1880),center+.01,-7.3)
            m.add(room(m.y[:N(center+.105)],'shell',62+j),.004,-12.3)
        else:
            m.add(room(m.y[:N(.188)],'bay',623),.006,-13.6)
        if j==2:
            m.add(rt(1490,.121,.44,.638,250,4510),.258,-13,.29)
            m.add(charging(.383,331,-.795,.144,'missile'),center-.016,-17.9)
        m.y=eq(m.y,(2840,-1.8))
        x=m.shape(.001,.067,48,10660 if not j else 5410)
        commit(k,x,('弹道擦过，压缩空气掠耳','近失弹，头盔贴边掠过','大型单位近失弹，告警扫频与气瓶振动')[j],(.214,.228,.263)[j],-18.25,-4.8,'仅用于近失，若同一枚已触发伤害则不要叠加。',scene='02'if j==0 else '04')
def hurt():
    for v in (False,True):
        reset()
        k='HurtV'if v else 'HurtD';d=.714 if v else .644
        m=Bus(d)
        m.add(p(1092,0,.226,.71,68,2740),.004,-4.8)
        m.add(p(1104,2,.239,.892,271,6420),.006,-5.8)
        m.add(p(1299,3,.117,.771,730,6400),.014,-7.4)
        m.add(pulse(.248,72,218,.019,.055,.002,harm=.32),.009,-3.4)
        m.add(p(1836,0,.263,.736,67,1790),.021,-4.2)
        m.add(fade(rt(1103,3.186,.286,.904,169,3160),.034,.09),.068,-12.8,.04)
        m.add(p(3061,2,.101,.713,90,2220),.077,-12.6,.12)
        m.add(room(m.y[:N(.208)],'shell'if v else 'cab',735),.005,-10.7)
        if v:
            m.add(p(2206,2,.184,.747,313,4120),.023,-11)
            m.add(p(1490,0,.277,1.273,203,4840),.093,-13)
            m.add(charging(.257,374,-.39,.083,'suit'),.038,-14.3)
        else:
            m.add(p(1771,0,.24,.893,501,7130),.028,-13.3)
            m.add(room(m.y[:N(.135)],'cargo',737),.021,-17.1)
        m.add(pulse(.182,59,31,.008,.065,.011,harm=.42),.165,-16.2)
        m.add(pulse(.17,59,22,.007,.054,.009,harm=.47),.284,-19.)
        x=eq(m.shape(.0007,.093,38,4510 if v else 8200),(380,-1.4),(1650,.78))
        commit(k,x,('舱外受伤，密封服折压、补气与闷响' if v else '舱内受伤，护板撞击与抽气'),.494,-16.,-4.37,'仅玩家扣除生命时，连击建议 0.126 秒限频，静默受击时可避开旁白。',scene='04' if v else '02')
def fleet():
    reset()
    d=14.64;ext=.789;m=Bus(d+ext)
    for i,(k,t,sp,lo,hi,gain,p0) in enumerate([(3598,27.17,.74,43,488,-20,.08),(1486,1.32,.712,280,2110,-31,-.24),(2118,0.,.892,85,902,-28,.19)]):
        m.add(rt(k,t,d+ext,sp,lo,hi),0,gain,p0)
    # Non-local ambient arcs follow a different tempo from active shots and never repeat the hit markers.
    for j,(at,p0) in enumerate([(.83,-.58),(1.46,.12),(2.093,.34),(4.706,.57),(6.816,-.37),(8.192,-.08),(8.47,.11),(9.06,.28),(11.106,-.63),(13.028,.5)]):
        f=(1806,1807,1808)[j%3]
        m.add(p(f,0,.79,.421-.024*(j%3),59,938),at,-8.4+(j%3)*1.1,p0)
        m.add(resonance(.58,[63+j*4,143+j*2,401],.14,309+j),at+.056,-12,p0*.57)
        m.add(p(952,j%5,.47,.43+j*.026,214,3090),at+.033,-16.45,p0)
        if j%3!=1:
            m.add(p('C_27P',j%6,.51,.61,135,941),at+.24,-17,p0+.07)
    m.add(room(m.y,'shell',195),0,-11)
    y=loopfold(eq(band(width(m.y,.78),43,3250),(136,-1.9),(600,-.7)),N(d))
    commit('FightBed',y,'外侧战场循环，交火能量沿缆绳和装甲传到压力服',.131,-19.4,-6.2,'外侧三阶段开始后淡入 .7 秒，清场时淡出 1.7 秒。无命中确认。','loop')
def generate():
    deflector();hull();enemy();flyby();hurt();fleet()
if __name__=='__main__':
    if 'deliver'in sys.argv:OUT=S
    generate()
