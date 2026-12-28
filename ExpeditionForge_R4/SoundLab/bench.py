"""The expedition dubbing stage. 48 kHz float, deterministic seeds, no opaque plug-ins.
Audio tracks are 1d mono or frames x channels. At the bus boundary we sum with calibrated
peak or 35 ms RMS matching. Loops have continuous end slopes. No source is rendered in place.
"""
from pathlib import Path
from functools import lru_cache
import csv,json,math,hashlib,time,sys,os
import numpy as np,soundfile as sf,soxr,pyloudnorm as loud
from scipy import signal as sig,ndimage as ndi
from cast import D,S,REF
SR=48000
SRC=D/'Sources'
MARKS=json.loads((D/'Index/Samples.json').read_text('utf8'))
KLIB={p.stem:p for p in (SRC/'Kenney').rglob('*.ogg')}
OLD={q['key']:q for q in csv.DictReader((D/'Notes/Old.csv').open(encoding='utf-8-sig'))}
CURRENT=set()
def reset():
    CURRENT.clear()
def info():
    return sorted(CURRENT)
def rng(seed):
    return np.random.default_rng(int(hashlib.sha256(str(seed).encode()).hexdigest()[:12],16))
def db(x):return 20*np.log10(np.maximum(1e-10,x))
def amp(db):return np.power(10.,np.asarray(db)*.05)
def peak(x):return float(np.max(np.abs(x)))
def rms(x):return float(np.sqrt(np.mean(x*x,dtype=np.float64)))
def maxrms(x,dur=.035):
    n=min(len(x),max(1,N(dur)));v=x*x
    if v.ndim>1:v=v.mean(axis=1)
    e=ndi.uniform_filter1d(v.astype(np.float64),n,mode='constant')
    return float(np.sqrt(max(np.max(e),1e-16)))
def unit(x,kind='pk'):
    p=rms(x) if kind=='rms' else (maxrms(x) if kind=='short' else peak(x))
    if p<1e-9:raise ValueError('attempt to normalize silence')
    return x/p
def level(x,gain=0,kind='pk'):return unit(x,kind)*amp(gain)
def mono(x):
    return x.mean(axis=1)if x.ndim==2 else x
def stereo(x):
    return x if x.ndim==2 and x.shape[1]==2 else np.repeat(mono(x)[:,None],2,axis=1)
def N(d):return int(round(d*SR))
def T(d):return np.arange(N(d),dtype=np.float64)/SR
def duration(k,default=None):return float(OLD[k]['sec'])if k in OLD else float(default)
def exact(x,n):
    if len(x)>=n:return x[:n].copy()
    return np.concatenate((x,np.zeros((n-len(x),)+x.shape[1:],x.dtype)),axis=0)
def env(x,curve):
    assert len(curve)==len(x)
    return x*curve[:,None] if x.ndim==2 else x*curve
def fade(x,entry=.001,exit=.02):
    z=x.copy()
    for a,back in ((entry,False),(exit,True)):
        n=min(max(0,N(a)),len(z))
        if n:
            j=slice(-n,None) if back else slice(None,n)
            curve=(.5-.5*np.cos(np.linspace(0,np.pi,n)))
            z[j]=env(z[j],curve[::-1]if back else curve)
    return z
def ramp(x,keys,log=True):
    t,v=zip(*keys)
    r=np.interp(np.arange(len(x))/SR,t,v)
    return env(x,amp(r)if log else r)
def pitch(x,speed):
    if abs(speed-1)<1e-6:return x
    return soxr.resample(x,SR*speed,SR,quality='HQ')
def rateconvert(x,s,rate=SR):
    return soxr.resample(x,s,rate,quality='HQ') if s!=rate else np.asarray(x,dtype=np.float64)
def pan(x,p):
    x=stereo(x)
    if np.isscalar(p):return x*np.sqrt([1.-p,1.+p])
    return x*np.sqrt(np.stack((1.-p,1.+p),axis=1))
def width(x,w):
    if x.ndim==1:return x
    c=mono(x)[:,None]
    return c+w*(x-c)
def band(x,lo=0,hi=0,order=2):
    y=x
    if lo:y=sig.sosfilt(sig.butter(order,lo,'highpass',fs=SR,output='sos'),y,axis=0)
    if hi:y=sig.sosfilt(sig.butter(order,hi,'lowpass',fs=SR,output='sos'),y,axis=0)
    return y
def bell(x,hz,gain,q=.82):
    a=10**(gain/40);w=2*math.pi*hz/SR;c=-2*math.cos(w);al=math.sin(w)/(2*q)
    return sig.lfilter([1+al*a,c,1-al*a],[1+al/a,c,1-al/a],x,axis=0)
def eq(x,*bands):
    for b in bands:x=bell(x,*b)
    return x
def sat(x,drive=1):
    y=soxr.resample(x,SR,2*SR)
    return exact(soxr.resample(np.tanh(drive*y),2*SR,SR),len(x))
def truepeak(x):return peak(soxr.resample(x,SR,4*SR,quality='HQ'))
def loudness(x):
    y=exact(x,max(len(x),N(.405)))
    return float(loud.Meter(SR).integrated_loudness(y))
def loudto(x,lu):return x*amp(lu-loudness(x))
def limit(x,ceil=-1.75,pre=.004,release=.039):
    """Linked lookahead envelope. A minimum limiter applied mostly to dense mixes."""
    n=max(2,N(pre))
    z=abs(x)
    if z.ndim==2:z=z.max(1)
    w=ndi.maximum_filter1d(z,2*n+1,mode='nearest')
    over=np.maximum(0,db(w)-ceil)
    # Peak hold with independent exponential release, implemented as peak minus a linear dB slope.
    ramp=np.arange(len(x))*(6./max(1,N(release)))
    decay=np.maximum.accumulate(over+ramp)-ramp
    gain=ndi.uniform_filter1d(decay,n,mode='nearest')
    return env(x,amp(-gain))
def compress(x,threshold=-22,ratio=2.8,attack=.011,release=.092,knee=6.,window=.015):
    p=x*x
    if p.ndim==2:p=p.mean(axis=1)
    w=ndi.uniform_filter1d(p,N(window),mode='nearest')
    d=10*np.log10(np.maximum(w,1e-12))-threshold
    over=np.where(d<-knee/2,0,np.where(d>knee/2,d,(d+knee/2)**2/(2*knee)))
    h=ndi.maximum_filter1d(over,N(attack),mode='nearest')
    index=np.arange(len(a:=h))*(5./max(1,N(release)))
    decay=np.maximum.accumulate(a+index)-index
    gain=ndi.uniform_filter1d(decay,N(attack),mode='nearest')
    return env(x,amp(-gain*(1-1/ratio)))
def loopfold(x,n):
    """Crossfade head to tail, then start the loop *after* the overlap."""
    extra=len(x)-n
    assert 2<=extra<=n
    phase=np.linspace(0.,np.pi*.5,extra)
    tail=env(x[:extra],np.sin(phase))+env(x[-extra:],np.cos(phase))
    return np.concatenate((x[extra:n],tail),axis=0)
def cycleproc(x,fun,guard=.07):
    g=min(len(x),N(guard))
    return fun(np.concatenate([x[-g:],x,x[:g]]))[g:g+len(x)]
def clip(x,lu=-16,ceiling=-3.,soft=.75,loop=False):
    """Match clip loudness, smooth extreme spikes. Fixed-length code does not stretch the source."""
    x=loudto(x,lu)
    if soft:
        # color only the outer part with a bounded polynomial, leave quiet detail and loop beds clean
        k=amp(ceiling)
        def transfer(y):
            u=np.abs(y)/(k*1.18)
            a=.62
            return np.sign(y)*k*1.18*np.where(u<a,u,a+(1-a)*np.tanh((u-a)/(1-a)))
        x=x*(1-soft)+transfer(x)*soft
    x=loudto(x,lu)
    if db(peak(x))>ceiling:
        fn=lambda z:limit(z,ceiling,.0019,.025)
        x=cycleproc(x,fn) if loop else fn(x)
    p=db(truepeak(x))
    if p>ceiling+.19:x*=amp(ceiling-p)
    return x
def raw(key,t=0,dur=None,ch=None,ratio=1.,mark=None,early=.0009,autostart=False):
    key=f'{key:04d}' if isinstance(key,int)else str(key)
    if key in MARKS:v=MARKS[key];f=D/v['path']
    elif key in KLIB:v=None;f=KLIB[key]
    elif key.isnumeric():v=None;f=SRC/'BigSoundBank'/(key+'.wav')
    else:raise KeyError(key)
    CURRENT.add(f.relative_to(D).as_posix())
    if mark is not None:t+=v['marks'][mark]['t']-early
    with sf.SoundFile(str(f))as stream:
        sr=stream.samplerate
        stream.seek(min(stream.frames,max(0,round(t*sr))))
        count=-1 if dur is None else max(1,round((dur*ratio+.003)*sr))
        x=stream.read(count,dtype='float64',always_2d=True)
    if not x.size:raise ValueError((key,t,dur))
    if ch=='m' or x.shape[1]==1:x=x.mean(1)
    elif ch is not None:x=x[:,int(ch)]
    y=rateconvert(x,sr*ratio)
    if autostart and peak(y)>1e-8:
        a=abs(y)
        if a.ndim==2:a=a.max(1)
        edge=int(np.flatnonzero(a>peak(a)*.025)[0])
        y=y[max(0,edge-N(early)):]
    return y[:N(dur)] if dur else y
def layer(key,dur=None,ratio=1.,lo=0,hi=0,fout=.02,fin=.0006,**kwargs):
    x=raw(key,dur=dur,ratio=ratio,**kwargs)
    return fade(band(x,lo,hi),fin,fout)
def noise(d,seed,lo=0,hi=0,ch=1):
    x=rng(seed).standard_normal((N(d),ch)) if ch>1 else rng(seed).standard_normal(N(d))
    return unit(band(x,lo,hi),'rms')
def pulse(d,base,sweep,drop,tau,delay=.001,phase=0,harm=.16):
    t=T(d)
    p=2*np.pi*(base*t+sweep*drop*(1-np.exp(-t/drop)))+phase
    a=np.exp(-t/tau)*(1.-np.exp(-t/max(1e-6,delay)))
    return fade(a*(np.sin(p)+harm*np.sin(2*p-.2)+.04*np.sin(3*p+.07)),0,min(.025,d*.3))
def resonance(d,freqs,decay,seed=4,trem=0):
    t=T(d);y=np.zeros_like(t);g=rng(seed)
    for i,hz in enumerate(freqs):
        f=hz*(1.+g.uniform(-.0025,.0025))
        y+=np.sin(2*np.pi*f*t+g.uniform(-.25,.25)+trem*np.sin(2*np.pi*4.5*t))*np.exp(-t/(decay*g.uniform(.68,1.21)))/(1+i*.52)
    return fade(y,.0005,min(.043,d*.32))
class Bus:
    def __init__(self,d,ch=2):
        self.y=np.zeros((N(d),ch)) if ch>1 else np.zeros(N(d))
        self.ch=ch; self.d=d
    def add(self,x,t=0,gain=0,panpos=None,kind='pk',gainshape=None):
        if isinstance(x,Bus):x=x.y
        q=N(t)
        a=max(0,-q);b=min(len(x),len(self.y)-q)
        if b<=a:return self
        y=stereo(x) if self.ch==2 else mono(x)
        y=level(y,gain,kind) if kind else y*amp(gain)
        if gainshape:y=ramp(y,gainshape)
        if self.ch==2 and panpos is not None:y=pan(y,panpos)
        self.y[q+a:q+b]+=y[a:b]
        return self
    def mix(self,x,t=0,gain=0,p=None):return self.add(x,t,gain,p,None)
    def shape(self,entry=.0005,exit=.028,lo=29.,hi=0):return fade(band(self.y,lo,hi),entry,exit)
def room(x,preset='bay',seed=40,w=.88):
    # Early specular taps arrive at successive path lengths / c. Short pressure-shell and close PA modes.
    par={
      'bay':([3.1,4.9,7.7,11.7,14.9,19.3,28.1,37.7,45.0],.87,.028,7200,155),
      'cargo':([2.6,6.4,9.9,13.3,17.2,22.7,25.1],.67,.024,6150,110),
      'cab':([.88,1.4,1.8,2.35,3.31,4.88,6.20],.182,.010,4250,226),
      'pa':([2.4,3.72,6.65,7.85,10.1,17.2,19.1],.59,.027,4900,186),
      'shell':([.15,.28,.37,.54,.83,1.18,2.71],.062,.003,5480,300),
      'glass':([.62,1.31,1.97,3.81,5.41],.153,.007,8100,530),
      'shaft':([7.5,12.3,18.6,33.3,51.9,58.1,76.4],1.54,.065,5190,155),
      'snow':([8.8,21.1,37.9,68.2,94.1,106.3],1.64,.16,3650,85)}
    taps,rt,pre,hi,lo=par[preset]
    r=rng(str((preset,seed)))
    t=T(rt*.92)
    ir=np.zeros((len(t),2))
    for j,path in enumerate(taps):
        pan0=r.uniform(-.9,.9)
        for c in range(2):
            m=pan0 if c else -pan0
            at=path/342.6-.00028*m
            idx=int(round(at*SR))
            if idx>0 and idx<len(ir):ir[idx,c]=(1 if j%4!=2 else -1)*(.53+.48*m)/(1+.47*j)
    late=r.standard_normal(ir.shape)
    d=np.maximum(0,t-pre)
    env0=np.minimum(1.,d/max(.002,rt*.018))*np.exp(-6.908*d/rt)
    late=env(late,env0)
    ir=band(ir,lo,hi,order=2)+band(late,lo*.72,hi*.63,order=2)*(1.8/(np.sqrt(np.sum(env0**2))+1e-9))
    x=mono(x)
    return width(np.stack([sig.oaconvolve(x,ir[:,i])for i in (0,1)],axis=1),w)
def safe_write(f,x,subtype='PCM_16'):
    f=f.resolve()
    if not (f.is_relative_to(D)or f.is_relative_to(S)):raise ValueError(f)
    assert np.isfinite(x).all() and peak(x)<.9999 and rms(x)>1e-7
    f.parent.mkdir(parents=True,exist_ok=True)
    tmp=D/'Temp'/('mix-'+f.stem+'.wav')
    sf.write(str(tmp),x,SR,subtype=subtype)
    tmp.replace(f)
def publish(k,x,desc,scene,role='oneshot',gain=None,comment='',out=None):
    target=(out or D/'Tests/Stage')
    sound=target/f'S_PS_{k}.wav'
    record=target/'Info'/f'{k}.json'
    if target==S: record=D/'Index/Delivered'/f'{k}.json'
    record.parent.mkdir(parents=True,exist_ok=True)
    if k in OLD:
        expected=OLD[k]
        assert int(expected['ch'])==(1 if x.ndim==1 else x.shape[1]),k
    safe_write(sound,x)
    md=dict(key=k,file=sound.name,scene=scene,description=desc,type=role,seconds=round(len(x)/SR,6),frames=len(x),
      channels=(x.shape[1]if x.ndim>1 else 1),sample_rate=SR,LUFS=round(loudness(x),2),dBTP=round(float(db(truepeak(x))),2),
      gain=gain,note=comment,sources=info(),sha256=hashlib.sha256(sound.read_bytes()).hexdigest())
    record.write_text(json.dumps(md,ensure_ascii=False,indent=2),'utf8')
    print(k,md['seconds'],md['LUFS'],md['dBTP'],flush=True)
    return md
