"""Passive inspection of a recorded UE master bus at reported key and state events.

No engine invocation or writes to a project. The self-test only reads our illustrative
07_MinInterval.wav and checks known cue anchors. Arbitrary field mixes have to be reviewed
by ear in addition to match scores.
"""
from carrier import *
from functools import lru_cache
import re
RATE=12000
def wrk(x,speed=1.):
    z=soxr.resample(mono(x),SR*speed,RATE,quality='HQ')
    z=sig.sosfilt(sig.butter(2,124.,fs=RATE,output='sos',btype='highpass'),z)
    return sig.lfilter([1.,-.79],[1.],z).astype('float32')
@lru_cache(38)
def cue(k,speed):
    return wrk(received(k),speed)
def correlations(y,q):
    # Correlation and mono ratio on identical length windows, with no automatic gain riding.
    assert len(q)<len(y) and len(q)>80
    x=sig.correlate(y,q,mode='valid',method='fft')
    s=np.r_[0.,np.cumsum(y.astype('float64')**2)]
    e=np.maximum(s[len(q):]-s[:-len(q)],1.e-7)
    z=float(np.dot(q,q));assert z>1.e-8
    return x/np.sqrt(e*z),x/z
def match(y,k,target,width=.216,pitches=(1.,),window=(0.,.45)):
    notes=[]
    for p in pitches:
        stamp=cue(k,p);off=round(RATE*window[0])
        q=stamp[off:round(RATE*window[1])]
        lo=max(0,round(RATE*(target-width))+off);hi=min(len(y),round(RATE*(target+width))+off+len(q))
        if hi-lo<=len(q):continue
        co,g=correlations(y[lo:hi],q)
        i=int(np.argmax(co));found=(lo+i-off)/RATE
        notes.append(dict(key=k,expected=round(target,6),pitch=p,seconds=round(found,6),
          delta_ms=round(1000.*(found-target),2),corr=round(float(co[i]),5),gain=round(float(g[i]),5),
          window=list(window)))
    if not notes:return dict(key=k,expected=target,status='capture-ended',corr=-1.)
    return max(notes,key=lambda r:r['corr'])
def repeat(y,k,pitch=1.,window=(0.,.48),level=.23,sep=.28):
    off=round(RATE*window[0]);q=cue(k,pitch)[off:round(RATE*window[1])]
    c,g=correlations(y,q)
    indices=sig.find_peaks(c,distance=int(sep*RATE),height=level)[0]
    return [dict(seconds=round((i-off)/RATE,6),corr=round(float(c[i]),5),gain=round(float(g[i]),5)) for i in indices[:40]]
def maxpeak(file):
    # Overlap the meters by 100 ms between 2-second blocks to avoid artificial boundary spikes.
    tp=0.;maxv=0.;nclip=0;clock=0.;c0=0;total=0.
    with sf.SoundFile(str(file))as stream:
        assert stream.samplerate==SR and stream.channels in (1,2)
        n=len(stream);ch=stream.channels
        for start in range(0,n,2*SR):
            a=max(0,start-N(.1));end=min(n,start+2*SR);b=min(n,end+N(.1))
            stream.seek(a);xx=stream.read(b-a,dtype='float32',always_2d=True)
            x=xx[start-a:end-a]
            hi=soxr.resample(xx,SR,SR*4,quality='HQ')[4*(start-a):4*(end-a)]
            v=peak(hi)
            if v>tp:
                tp=v;clock=start/SR+(np.argmax(np.abs(hi))//ch)/(SR*4)
            maxv=max(maxv,peak(x));nclip+=int(np.count_nonzero(np.abs(x)>=32767/32768.))
            c0+=x.size;total+=float(np.sum(x**2))
    return dict(sr=SR,frames=n,seconds=round(n/SR,6),channels=ch,dBTP=dbnum(tp),dBFS=dbnum(maxv),
           peak_time=round(float(clock),5),rms_dbfs=dbnum((total/c0)**.5),full_scale_count=nclip)
def anchors(y,shots,hz):
    rows=[]
    for i,info in enumerate(shots,1):
        t=info['fired']/hz
        r=[match(y,'Charge',t-.70,window=(.02,.663)),match(y,'Fire'+str(i),t,window=(.0,.21)),
           match(y,'Cycle',t+.34,window=(.045,.83))]
        if i==3:r.append(match(y,'Last',t+1.2,window=(0.,.51)))
        if 'arrived'in info:
            hit=info['arrived']/hz
            r+=[match(y,'Impact1',hit,pitches=(.937,1.),window=(0.,.235)),
                match(y,'Impact2',hit,pitches=(1.024,1.),window=(0.,.235)),
                match(y,'Heavy',hit,pitches=(1.,1.018),window=(.325,.791)),
                match(y,'!CoreBreak',hit,pitches=(.962,),window=(.11,.824))]
        for m in r:m['fire_index']=i
        rows.extend(r)
    return rows
def switches(y,ev,hz):
    out=[]
    for e,f in zip(ev,ev[1:]):
        key=None
        if f[3]!=e[3]:key='Lock'if f[3]else'Exit'
        if f[13]>e[13]:key='Dry'
        if e[6] and not f[6] and e[8]==f[8]:key='Abort'
        if key:out.append(match(y,key,f[0]/hz,window=(0.,.49)))
    return out
def review(tag):
    assert re.fullmatch(r'[a-zA-Z0-9_\-]+',tag)
    log=WORK/'Checks'/('bastion-'+tag+'.json')
    src=load_json(log)
    report=src['data']
    hz=report['fixed_hz']
    ins=report.get('inspection') or src.get('inspection')
    assert ins and ins['audio'] and 'DETERMINISTIC' in ins['mode'].upper(), 'No deterministic master mix in the report'
    master=Path(ins['soundPath'])
    assert master.resolve().is_relative_to(WORK.parent) and master.name=='Dome_bastion_'+tag+'.wav'
    print('Master',master.name,'status',src['status'])
    y,s=sf.read(str(master),dtype='float32',always_2d=True)
    assert s==SR and len(y)>SR
    processed=wrk(y);del y
    out=dict(status=src['status'],slug=tag,hz=hz,source=master.name,source_hash=hexsum(master),
         log=log.name,log_hash=hexsum(log),mode=ins['mode'],ticks=ins['ticks'],secs=round(ins['seconds'],6),
         file=maxpeak(master),shot_matches=anchors(processed,report['activations'],hz),
         control_matches=switches(processed,report['gun_events'],hz))
    out['duration_minus_steps_ms']=round((out['file']['seconds']-out['secs'])*1000.,3)
    out['global_search']={k:repeat(processed,k,p,window=w)for k,p,w in [
        ('Charge',1.,(.05,.66)),('Abort',1.,(0.,.441)),('Fire1',1.,(0.,.26)),('Fire2',1.,(0.,.26)),('Fire3',1.,(0.,.26)),
        ('RadioReady',1.,(.08,1.53)),('RadioCount',1.,(.016,.997)),('RadioPost',1.,(.16,1.699)),
        ('!VoiceHeavy',1.,(.13,1.509)),('!VoiceHeavyOpen',1.,(.09,1.51)),('!VoiceClearRescue',1.,(.121,1.709)),
        ('!CoreBreak',.962,(.13,.89))]}
    print(out['file'])
    for k,v in out['global_search'].items():print(k,v)
    for row in out['shot_matches']+out['control_matches']:
        print(row['key'],round(row['expected'],3),row.get('delta_ms'),row.get('pitch'),row['corr'],row.get('gain'))
    store_json(ROOT/('Native_'+tag+'.json'),out)
    return out
def self_test():
    source=DEMOS/'07_MinInterval.wav';x,s=sf.read(str(source))
    assert s==SR
    y=wrk(x)
    tests=[('RadioReady',.9,1.,(.08,1.52)),('RadioCount',6.81,1.,(.055,.965)),
           ('Fire1',1.87,1.,(.0,.21)),('Fire2',5.22,1.,(.0,.21)),('Fire3',8.57,1.,(.0,.21)),
           ('Impact1',2.61,.937,(.0,.208)),('Heavy',2.61,1.018,(.325,.77)),
           ('Heavy',9.13,1.,(.325,.77)),('Cycle',8.91,1.,(.045,.83)),('Dry',11.598,1.,(.0,.31))]
    for name,tm,pit,win in tests:
        item=match(y,name,tm+.057,.18,(pit,),win)
        print(name,tm,item['seconds'],item['corr'])
        assert abs(item['seconds']-tm)<.002
    print(maxpeak(source))
if __name__=='__main__':
    if len(sys.argv)==1:self_test()
    else:
        for tag in sys.argv[1:]:review(tag)

