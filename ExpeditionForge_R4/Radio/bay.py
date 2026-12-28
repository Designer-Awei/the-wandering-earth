"""Long-form ambient perspective for the freight bay only.
No gameplay events or close sounds are added. The original room playback
component, timing and volume duck still belong to BattlefieldMix.
"""
import sys
sys.dont_write_bytecode=True
from mix import *
from haul import spot,provenance
DEST=R/'Bay'
DEST.mkdir(exist_ok=True)
TOTAL=57.37
rng=np.random.default_rng(78014)
def stereo_ir(duration,lo,hi,onset,early):
    t=length(duration)
    e=np.exp(-t*6.2/duration)
    gate=np.clip((t-onset)/.071,0.,1.)**2
    room=bus(duration)
    for ch in (0,1):
        rumble=filt(rng.normal(size=len(t)),lo,488,2)
        ring=filt(rng.normal(size=len(t)),487,hi,2)
        v=(rumble+.392*ring*np.exp(-t*2.9))*e*gate
        v*=.903/np.linalg.norm(v)
        for sec,power in early:
            i=n(sec+(.00741 if ch else .0))
            v[i]+=power
        room[:,ch]=v
    return room
def fold(x):
    k=n(TOTAL)
    x[:len(x)-k]+=x[k:]
    return x[:k]
def layer_air(b):
    # A single long non-repeating fan recording runs through the full wrap.
    # Cross-fades bridge motor changes on the exposed side of the loading area.
    air=spot(3598,3.148,TOTAL+2.,1.023,90,3622)
    air=rmsset(fade(air,2.,2.),-35.2)
    left=air+.229*np.roll(air,n(.0117))
    right=air+.319*np.roll(air,n(.0261))
    b[:len(air)]+=np.column_stack((left,right))
    for i,(at,src0,rate,lr,level) in enumerate([
        (0.,1.39,.728,-.42,-35.9),(13.2,1.748,.884,.38,-38.4),
        (26.9,3.377,.793,-.27,-34.9),(40.2,.058,.617,.18,-37.5),
        (53.1,6.008,.724,.28,-37.3)]):
        a=spot(1032,src0,17.1 if i!=4 else 6.35,rate,33,384)
        y=fade(a,(1.93 if not i else 3.18),(2.02 if i==4 else 3.58))
        lay(b,rmsset(y,level),at,0.,lr)
    arc=spot(1486,.91,15.61,1.215,322,4260)
    for i,(at,dur,lr) in enumerate([(5.067,3.809,-.755),(28.166,6.5,.68),(47.27,5.005,-.31)]):
        a=fade(arc[n(i*4.149):n(i*4.149+dur)],dur*.4,dur*.56)
        lay(b,rmsset(a,-44.5),at,0.,lr)
def score_room():
    old=sound('RaiderBed')
    # Original field recordings are cut before the diffuse tail, so a
    # second repetition of the 12.3 s sequence cannot survive.
    starts=[.122,.951,2.247,4.058,4.516,5.833,7.388,8.121,9.135,10.268,10.421]
    spans=[.728,.714,.912,.44,.576,.806,.908,.733,.667,.374,.937]
    grains=[fade(mono(old[n(t):n(t+span)]),.012,.112) for t,span in zip(starts,spans)]
    near=stereo_ir(1.31,62,3180,.031,[(.019,.4),(.039,-.26),(.084,.23),(.144,-.113)])
    shaft=stereo_ir(2.55,42,2050,.063,[(.076,-.28),(.131,.311),(.182,-.24),(.296,.187),(.481,-.135)])
    b=bus(TOTAL+4)
    layer_air(b)
    def depth(a,t,wet,lr,target,far):
        ir=shaft if far else near
        echo=sg.fftconvolve(a[:,None],ir,mode='full',axes=0)
        dst=np.zeros_like(echo)
        dst[:len(a)]=pan(a,lr)
        dst+=pan(echo*(-wet),lr*.28)
        lay(b,pk(dst,target),t)
    # The chapter starts the room stem under the intro film. There is
    # diffuse activity at 8.64 s, then a clear slot for the radio handoff.
    phrases=[
        (.212,2,-.39),(.555,7,.53),(2.216,6,-.27),(5.668,9,-.65),(5.898,5,.37),
        (7.722,0,.72),(8.299,1,-.37),(9.374,3,.63),(11.311,7,-.53),
        (13.497,4,.65),(14.203,1,-.13),(14.458,5,-.48),(16.837,6,.29),
        (19.123,3,.65),(19.445,8,.36),(19.78,0,-.43),(21.88,2,.23),
        (24.991,10,-.66),(25.417,1,.52),(27.661,8,.28),(28.541,7,-.83),
        (30.326,9,-.23),(30.644,3,-.69),(31.483,5,.63),(34.79,1,.36),
        (36.466,6,-.45),(36.771,2,.78),(38.92,7,-.73),(41.017,4,-.35),
        (42.889,0,.64),(43.533,1,-.29),(43.747,7,-.67),(46.787,9,.16),
        (49.225,5,-.46),(49.793,8,-.37),(50.051,2,.48),(52.997,6,.14),
        (54.835,0,-.44),(55.29,3,.48),(56.791,7,-.63)]
    for i,(t,j,lr) in enumerate(phrases):
        far=(i%7 in (0,1,4,6))
        a=stretch(grains[j],rng.uniform(.785,1.189))
        a=filt(a,57 if far else 85,rng.uniform(770,1580) if far else rng.uniform(1710,2860))
        lev=rng.uniform(-15.6,-10.8) if far else rng.uniform(-11.7,-7.9)
        if 8.9<t<10.93 or 11.95<t<13.78:lev-=4.
        depth(a,t,1.24 if far else .69,lr,lev,far)
    # Sporadic contact through the structure. The pressurized fan bed
    # and the chain returns have independent, continuous perspectives.
    for i,(time_,idx,offset,speed,span,lr,lev) in enumerate([
        (.812,359,1.141,.568,1.945,.66,-15.3),(4.096,2359,.231,.757,1.783,-.62,-19.2),
        (8.822,1771,.015,.493,.642,.32,-17.1),(10.462,1133,5.138,.643,2.136,-.42,-19.4),
        (15.935,53,4.73,.412,.927,-.48,-18.7),(17.86,359,2.493,.561,1.512,.75,-17.2),
        (23.803,1490,.158,.563,1.162,-.39,-15.2),(27.823,359,1.067,.731,1.737,-.68,-17.5),
        (32.846,1134,1.386,.732,1.854,.52,-16.8),(35.832,1771,.015,.619,.748,-.49,-16.0),
        (38.253,53,4.612,.793,.607,.63,-14.3),(45.221,2359,.274,.638,1.26,-.63,-20.6),
        (50.422,359,1.642,.483,2.648,.59,-17.5),(53.522,1133,8.451,.93,1.418,-.77,-17.8)]):
        depth(spot(idx,offset,span,speed,69,2137),time_,.677,lr,lev,i%3==0)
    bulk=mono(sound('HullShock'))
    for i,t in enumerate([3.011,8.373,11.213,18.011,24.844,31.993,40.615,43.801,47.516,56.469]):
        x=filt(stretch(bulk,rng.uniform(.55,.899)),41,488)
        depth(x,t,1.2 if i%2 else .96,rng.uniform(-.43,.47),rng.uniform(-13.7,-8.9),True)
    b=fold(b)
    b=filt(np.vstack((b[-n(.421):],b)),38,4920)[n(.421):]
    return peak_guard(rmsset(b,-22.12),-4.1)
def save_bay():
    y=score_room()
    f=DEST/'S_PS_RaiderBed.wav'
    sf.write(f,y,N,subtype='PCM_16')
    x,h=sf.read(f)
    assert h==N and x.ndim==2 and len(x)==n(TOTAL)
    m=stats(x)
    # Measure the old repeating envelope period on mono-compatible energy.
    chunks=x[:len(x)//480*480].reshape(-1,480,2)
    env=10*np.log10(1.e-11+np.mean(chunks**2,axis=(1,2)))
    corr=float(np.corrcoef(env[:-1230],env[1230:])[0,1])
    delta=float(np.max(np.abs(x[-1]-x[0])))
    print(m,'old loop envelope correlation',round(corr,3),'seam',round(delta,5))
    assert m['peak_dbtp']<-3.4 and abs(corr)<.25 and delta<.02
    prints={'RaiderBed':dict(m,sha256=sha(f),loop=True)}
    report=dict(prints=prints,sources=provenance,project=files,old_cycle_correlation=corr,loop_boundary_delta=delta)
    (R/'Bay.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':save_bay()
