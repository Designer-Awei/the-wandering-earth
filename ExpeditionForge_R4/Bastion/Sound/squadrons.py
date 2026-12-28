"""EVA telemetry: two asynchronous wide-area battle channels and four one-emitter burst calls.
The fixed firing solution and the ships' hit reports stay isolated from these background cues.
"""
from carrier import *
from breach import descending

def transmission(hostile,i,far=False):
    engine='red' if hostile else 'blue'
    key=engine+str(i)+'-'+str(far);g=rng(key)
    a=[.89,.923,1.052,.987,.958,1.019][i%6]
    # Contact radio and weapon vibration, with a short, irregular dry front.
    d=.218 if hostile else .259
    m=Bus(d,1)
    if hostile:
        m.add(hit(['E_18P','D_24P'][i%2],i%4,.057,a*.863,1150,6910),.0001,-14.,kind='short')
        m.add(hit('P_34P',i%8,.09,a*1.11,287,5150),.0014,-10.1,kind='short')
        m.add(hit(2206,i%7,.069,.972*a,651,4810),.003,-7.2)
        m.add(descending(.115,479*a,151*a,.018,.0061,key),.0039,-4.1)
        m.add(modes(.14,[532,842,1143,2047],.029,key+'rail',.27),.0057,-12.1)
        m.add(hit(952,3+i%2,.07,.881*a,611,4560),.024,-14.1)
        m.add(hit(1987,i%4,.066,.772,385,3760),.034,-11.7)
        m.add(noise(.11,key+'channel',760,4560)*np.exp(-T(.11)/.039),.0005,-7.6)
    else:
        m.add(hit('C_27P',i%10,.11,.954*a,187,4180),.0,-10.,kind='short')
        m.add(hit('G_24P',i%8,.078,.825*a,631,4530),.001,-15.7,kind='short')
        m.add(descending(.137,311*a,103*a,.028,.011,key),.002,-3.9)
        m.add(hit(3063,0,.063,.632*a,251,4160),.016,-9.7)
        m.add(hit(1988,i%2,.086,1.28*a,415,5170),.047,-8.4)
        m.add(modes(.157,[249,543,882,1617],.037,key+'headset',.29),.009,-13.4)
        m.add(noise(.16,key,115,1174)*np.exp(-T(.16)/.051),.006,-6.8)
    m.add(rec(3224,10.42+g.uniform(.2,27.1),.124,.96,61,521,.007,.076),.033,-18.8)
    y=sat(level(m.shape(.00025,.054,104 if hostile else 72,5700),-4.72,'short'),1.35)
    if far:
        y=band(y,137 if hostile else 105,2240 if hostile else 1640,order=3)
        y=eq(y,(710,-1.44),(1470 if hostile else 586,1.7))
    else:
        y=eq(y,(2260 if hostile else 1100,1.38),(3470,-1.28))
    return y

def point(hostile,variant):
    k=('Hostile' if hostile else 'Friend')+str(1+variant)
    d=[[.552,.498],[.486,.546]][int(hostile)][variant]
    m=Bus(d,1)
    # Different groups retain distinct cadence even when positioned at equal range.
    cadence=([0.,.064,.133] if not variant else [0.,.067,.178,.243]) if hostile else (
            [0.,.092,.190] if not variant else [0.,.097])
    for j,t in enumerate(cadence):
        m.add(transmission(hostile,j+variant*4),t,(-3.2,-4.7,-3.72,-5.1)[j])
    y=m.y
    link=radiation(y[:N(cadence[-1]+.09)],k,1.04 if hostile else 1.42,.6)
    m.add(link,.00145,-12.7)
    m.add(hit(3061 if hostile else 1824,variant,.085,.892 if hostile else .764,474,4130),
          cadence[-1]+(.067 if hostile else .098),-12.4)
    m.add(modes(.197,[387,652,998] if hostile else [235,561,820],.047,k,.26),
          cadence[-1]+.022,-15.8)
    y=m.shape(.00018,.068,124 if hostile else 86,5700 if hostile else 5100)
    y=ramp(y,[(.0,0),(.022,.8),(.059,0),(.236,-.4),(.443,-4.2)])
    return emit(k,y,('对方装甲通道，短间距脉冲'if hostile else'己方装甲通道，低脉冲和回抽')+f'，{len(cadence)} 发',
        'eva_point',.249 if hostile else .226,
        '同一士兵的本轮点射开始时，在武器或角色位置触发一种。',-19.74 if hostile else -19.3,
        -5.97,priority=1,anchor='burst_begin',offset=0.,voice_scale=.53,
        note='已含组内射击节奏。切勿每发叠播。近身友方与敌方各优先保留一条，远处交给阵营底声。',
        cadence=cadence,spatial=True)

def scene(hostile):
    k=('Hostile' if hostile else 'Friend')+'Bed'
    d=17.318 if hostile else 13.742;cross=.842 if hostile else .761;l=d+cross
    m=Bus(l);g=rng(k)
    # Very low continuous frame contact fills the spaces between distant receiver events.
    base=rec(3225 if hostile else 3224,53.167 if hostile else 15.813,l,.714 if hostile else .671,
        59 if hostile else 42,673 if hostile else 558,.0,.0)
    m.add(base,0,-18.2)
    p=rec(3598,(17.491 if hostile else 32.818),l,.887,93,819,.0,.0)
    m.add(p,0,-20.7)
    t=T(l)
    frame=noise(l,k+'shell',253,1810,2)
    frame=env(frame,.46+.20*np.cos(t*.98)+.12*np.cos(t*1.427))
    m.add(width(frame,.67),0,-24.)
    # Alternating lanes; leave a quiet break in both feeds, with no hard scene cut baked in.
    attacks=(
       [(.24,2,.66,-5.1),(.769,4,.57,-2.1),(1.938,2,-.52,-6.7),(2.799,4,-.41,-4.1),
        (4.502,3,.24,-5.1),(4.96,2,-.74,-1.6),(5.61,4,.51,-3.7),(7.13,3,.53,-6.8),
        (7.847,3,-.42,-1.3),(9.562,2,-.14,-5.),(10.061,3,-.4,-2.7),(10.442,4,.44,-4.1),
        (12.318,4,-.59,-1.7),(13.382,2,.08,-3.3),(14.672,3,.64,-4.),(15.922,3,-.52,-5.3),
        (16.612,4,.74,-2.1),(17.181,2,-.2,-6.3)]
       if hostile else
       [(.114,3,-.38,-5.1),(.885,2,-.21,-2.6),(1.821,3,.32,-1.6),(2.595,2,.28,-3.1),
        (3.869,4,-.56,-.6),(5.158,2,.47,-4.9),(5.874,3,-.19,-3.),(6.143,2,.46,-3.8),
        (7.456,3,-.41,-2.9),(8.041,2,-.26,-1.3),(9.482,4,.47,-4.3),(10.33,3,-.62,-1.),
        (11.412,2,.34,-2.6),(12.98,3,-.34,-4.7),(13.633,2,.18,-3.2)])
    library=[transmission(hostile,j,True) for j in range(10)]
    for j,(t0,n,p0,g0) in enumerate(attacks):
        dt=g.uniform(.063,.076) if hostile else g.uniform(.089,.108)
        ratio=g.uniform(.79,1.056) if hostile else g.uniform(.71,.975)
        for z in range(n):
            t=t0+z*dt+g.uniform(0,.009)
            p=float(np.clip(p0+(z-1)*.042,-.78,.78))
            q=pitch(library[(3*j+z)%len(library)],ratio)
            m.add(q,t,-6.76+g0+g.uniform(-1.5,1.3),p)
            if z==n-1:
                s=radiation(q,k+str(j),1.36,.88)
                m.add(s,t+.003,-16.5+g0,-.19*p)
        if j%3==1:
            m.add(hit(2206,j%7,.12,.78,493,3620),t0+.303,-18.+g0,-p0*.64)
    # Isolated off-axis structure strikes and short suit jet manoeuvres.
    for j,t0 in enumerate([1.479,3.389,6.616,8.267,11.32,14.317,16.054] if hostile else [1.292,4.45,6.944,8.417,11.954,13.388]):
        s=g.uniform(.61,1.05);p0=float(g.uniform(-.77,.77))
        m.add(hit(1806 if j%2 else 1808,0,.469,s,74,831),t0,-9.1+g.uniform(-1.3,1.2),p0*.57)
        m.add(hit(2205,2+j%4,.154,s,319,1950),t0+.01,-14.5,p0)
        m.add(modes(.472,[149,231,363,801],.152,k+str(j),.37),t0+.043,-14.,-.4*p0)
        m.add(rec(2359,2.276,.309,s,175,923,.017,.177),t0+.078,-15.2,p0*.42)
    for j,t0 in enumerate([2.112,8.719,13.797] if hostile else [3.271,6.378,9.021,12.379]):
        a=rec(1490,.045,.762,.78,179,1970,.13,.219)
        slope=np.linspace(-.81,.58,len(a))*(-1 if hostile else 1)
        m.add(a,t0,-15.74,slope)
        m.add(fade(noise(.737,k+'jet'+str(j),155,781),.11,.362),t0,-17.,.19*(-1)**j)
    z=loopfold(eq(band(m.y,53,4690,2),(184,-.47),(440,-.55),(1650,-1.84),(3340,-1.21)),N(d))
    return emit(k,z,'舱外对方分队远处点射、机动和桁架受击' if hostile else '舱外己方分队回击、近侧喷口与沿梁传导',
       'eva_bed',.128 if hostile else .119,
       '本阵营处于交战状态时淡入，最后一组本方单位脱离后淡出。',-20.77 if hostile else -20.34,
       -6.76,loop=True,colour=.35,priority=1,anchor='squad_active',offset=0.,voice_scale=.48,
       note='单实例常速。以 0.55 秒淡入、1.18 秒淡出。两层并用时将旧 FightBed 增益限制在 0.045–0.063，保留头盔 Pressure。')
if __name__=='__main__':
    for red in (False,True):
        for i in (0,1):point(red,i)
        scene(red)

