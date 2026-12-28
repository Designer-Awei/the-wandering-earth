"""Project-local audio workstation for the game's turret and EVA soundscape.
Only the read-only sample and DSP library from SoundLab is imported. All outputs stay here.
"""
from pathlib import Path
import os,sys,hashlib,json,csv,math
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parents[1]
HOME=WORK/'SoundLab'
os.environ['CUDA_VISIBLE_DEVICES']=''
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
sys.dont_write_bytecode=True
sys.path.insert(0,str(HOME))
from bench import (np,sf,sig,ndi,SR,MARKS,soxr,rng,db,amp,peak,rms,maxrms,unit,level,mono,stereo,
    N,T,exact,env,fade,ramp,pitch,rateconvert,pan,width,band,bell,eq,sat,truepeak,loudness,loudto,
    limit,compress,loopfold,cycleproc,clip,noise,pulse,resonance,room,Bus)
WAV=ROOT/'Wav'; DEMOS=ROOT/'Preview'; NOTES=ROOT/'Meta'; RAW=ROOT/'Takes'; RADIO=ROOT/'Radio'
ASSETS=WORK/'Art/Sound'
PREFIX='S_BS_'
for f in (WAV,DEMOS,NOTES,RAW,RADIO):f.mkdir(exist_ok=True)
def output(dest):
    assert dest.resolve().is_relative_to(ROOT)
    return dest
def store_json(dest,items):
    tmp=output(dest.with_suffix('.tmp'))
    tmp.write_text(json.dumps(items,indent=2,ensure_ascii=False,allow_nan=False)+'\n','utf8')
    tmp.replace(output(dest))
def table(dest,fields,rows):
    tmp=output(dest.with_suffix('.tmp'))
    with tmp.open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.writer(f);writer.writerow(fields);writer.writerows(rows)
    tmp.replace(output(dest))
def hexsum(f):
    with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def load_json(f):
    return json.loads(f.read_text('utf-8-sig'))
def pcm(dest,x,fmt='PCM_16'):
    """Symmetrical integer rounding, no dither/noise on game loops. Same-directory atomic write."""
    assert x.ndim in (1,2) and len(x)>8 and np.isfinite(x).all() and 0.0001<peak(x)<.9999,(dest,peak(x))
    tmp=output(dest.with_name('.'+dest.stem+'.new'))
    if fmt=='PCM_16':x=np.rint(np.clip(x,-1,32767./32768)*32768).astype('int16')
    sf.write(str(tmp),x,SR,format='WAV',subtype=fmt)
    tmp.replace(output(dest))
def destination(k):return (RADIO if k.startswith('Radio') else WAV)/(PREFIX+k+'.wav')
def received(k):
    f=destination(k) if not k.startswith('!') else ASSETS/('S_PS_'+k[1:]+'.wav')
    y,s=sf.read(str(f),dtype='float64');assert s==SR
    return y
with (HOME/'Credits.csv').open(encoding='utf-8-sig') as f:
    legal={r[1]:r for r in list(csv.reader(f))[1:] if len(r)>6 and r[3]=='CC0'}
used={};verified=set()
def rec(k,tm,d,r=1.,hp=0,lp=0,fin=.001,fout=.03,mark=None,side='mid',flip=False):
    """Licensed raw recordings, never asset rips. Decode just the required slice."""
    key=f'{k:04d}'if isinstance(k,int)else k
    m=MARKS[key]
    path=m['path'];f=HOME/path
    assert path in legal and f.resolve().is_relative_to(HOME/'Sources'),path
    if path not in verified:
        assert hexsum(f)==legal[path][5],path
        verified.add(path)
    if mark is not None:tm+=m['marks'][mark]['t']-.00104
    tm=max(0.,tm)
    with sf.SoundFile(str(f))as stream:
        s=stream.samplerate
        stream.seek(round(s*tm))
        y=stream.read(max(1,int(math.ceil(s*(d*r+.002)))),dtype='float64',always_2d=True)
    if side=='mid' or y.shape[1]==1:y=mono(y)
    elif isinstance(side,int):y=y[:,side]
    if not len(y):raise ValueError((k,tm,d))
    y=rateconvert(y,s*r)[:N(d)]
    if flip:y=y[::-1]
    used.setdefault(path,[]).append([round(tm,5),round(len(y)/SR,5),round(float(r),5),bool(flip)])
    return fade(band(y,hp,lp),fin,min(fout,.48*len(y)/SR))
def hit(k,j,d,r=1.,hp=0,lp=0,fin=.00025,fout=.024,side='mid'):
    return rec(k,0,d,r,hp,lp,fin,fout,j,side)
def mechswell(d,first,last,seed,partials=(1,.48,.28,.18,.06),rough=.08,phase=0.,drift=.0):
    """Rotor rate follows a shallow S curve. Harmonics share the shaft but rub at different rates."""
    t=T(d);g=rng(seed)
    u=t/d
    a=first+(last-first)*u*u*(3.-2.*u)
    a*=1.+drift*np.sin(t*2*np.pi*1.7+g.uniform(-1.,1.))+.0025*np.sin(57*t)
    ph=np.cumsum(a)*(2*np.pi/SR)+phase
    y=np.zeros_like(t)
    for j,p in enumerate(partials):
        y+=p*np.sin((j+1)*ph+.05*np.sin(t*(4+j*2.7))+g.uniform(-.42,.42))
    if rough:y*=1.+noise(d,'rotor'+str(seed),3,81)*rough
    return fade(y,min(d*.06,.008),min(d*.18,.051))
def modes(d,tones,tau,seed,grit=.12):
    """Damped metal vibrations with deterministic irregular modal spacing and a small motor flutter."""
    g=rng(seed);t=T(d)
    y=np.zeros_like(t)
    for index,f in enumerate(tones):
        q=g.uniform(.86,1.15);m=g.uniform(-.91,.91)
        a=np.exp(-t/(tau*q*(1.-.45*index/len(tones))))
        y+=a*np.sin((2.*np.pi*f*g.uniform(.995,1.005))*t+m+.11*np.sin(t*27+2*m))*g.uniform(.71,1.21)/(1.+.31*index)
    if grit:y*=1+grit*noise(d,'rub'+str(seed),2,53)
    return fade(y,.00065,min(.09,d*.22))
def radiation(x,seed,scale=1.,side=.32):
    """Accelerometer pickup. Sub-millisecond metal arrivals into two mounts, then a dispersed tail."""
    g=rng(seed);span=.27*scale;t=T(span);ir=np.zeros((len(t),2))
    for j,lag in enumerate([.00032,.00071,.00113,.00173,.00274,.00398,.00667,.00936,.01225,.0171]):
        m=g.uniform(-.27,.27)
        for c in range(2):
            d=round((lag*scale+(1.-2*c)*m*.00012)*SR)
            ir[max(2,d),c]+=(-1 if j%4==2 else 1)*(1+(2*c-1)*m)*np.exp(-lag/.0069)
    for j,(hz,width0,delay,decay,lvl)in enumerate(((2900,1890,.0004,.013,.64),(882,558,.0018,.030,.7),(331,210,.0038,.048,.57),(143,66,.0066,.082,.32))):
        a=np.maximum(0,t-delay*scale)
        b=band(g.standard_normal(ir.shape),max(26,(hz-width0)/scale),(hz+width0)/scale)
        r=env(b,(1.-np.exp(-a/.00176))*np.exp(-a/(decay*scale)))
        ir+=r*lvl/max(.001,np.sqrt(np.sum(r*r)/2))
    ir=band(ir,87,7400,2)
    inp=mono(x)
    y=np.stack([sig.oaconvolve(inp,ir[:,i])for i in (0,1)],axis=1)
    return width(y,side)
def recenter(x,split=128):
    """Centre LF energy. Preserve channel sum and avoid phase cancellation on small speakers."""
    if x.ndim==1:return x
    mid=mono(x);side=band((x[:,0]-x[:,1])*.5,split)
    return np.stack([mid+side,mid-side],axis=1)
def shape(x,lu,cap,colour=.67,loop=False):
    if loop:
        x=cycleproc(x,lambda z:recenter(band(z,28),125.),.16)
    else:
        x=fade(recenter(band(x,24)),.00023,.013)
    y=clip(x,lu,cap,soft=colour,loop=loop)
    p=float(db(truepeak(y)))
    if p>cap:y*=amp(cap-p-.015)
    return y
def dbnum(x):return round(float(db(max(1e-10,x))),4)
def emit(k,arr,desc,group,gain,trigger,lu,cap,loop=False,note='',priority=2,colour=.69,**extras):
    x=shape(arr,lu,cap,colour=colour,loop=loop)
    name=PREFIX+k;dest=destination(k)
    pcm(dest,x)
    y=received(k)
    recd=dict(name=name,key=k,file=dest.name,gain=float(gain),loop=bool(loop),seconds=round(len(y)/SR,7),
      frames=len(y),channels=1 if y.ndim==1 else y.shape[1],trigger=trigger,group=group,
      priority=priority,description=desc,note=note,sample_rate=SR,bits=16,
      LUFS=round(loudness(y),3),dBTP=dbnum(truepeak(y)),dBpeak=dbnum(peak(y)),rms35=dbnum(maxrms(y)),
      source_count=len(used),sha256=hexsum(dest))
    recd.update(extras)
    store_json(NOTES/(k+'.json'),dict(**recd,fragments=used))
    used.clear()
    print(f"{k:16} {recd['seconds']:6.3f}s  {recd['LUFS']:6.2f}LUFS  {recd['dBTP']:6.2f}dBTP  x{gain}",flush=True)
    return recd

