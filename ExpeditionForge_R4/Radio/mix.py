"""B5's local emergency comms. All speech is existing project takes; no TTS or network.
Output in this isolated Radio directory only. Run with Afterlight/venv/Scripts/python.exe.
"""
from pathlib import Path
import hashlib,json,math
import numpy as np
import soundfile as sf
from scipy import signal as sg
from scipy.ndimage import uniform_filter1d, maximum_filter1d

R=Path(__file__).resolve().parent
B=R.parent
assert B.parent.name=='B5_Horizon'
src=B.parent.parent/'ExpeditionForge_R4'
d=src/'SoundLab'
lib=src/'Art/Sound'
out=R/'Waves'
out.mkdir(exist_ok=True)
N=48000
g=np.random.default_rng(47071)
def n(t):return round(t*N)
def amp(v):return 10.**(np.asarray(v)/20.)
def db(x):return float(20*np.log10(max(1.e-10,float(x))))
def rms(a):return float(np.mean(np.square(a))**.5)
def length(s):return np.arange(n(s))/N
def shape(a,p):
    if a.ndim==2 and np.ndim(p):p=p[:,None]
    return a*p
def fade(a,up,down):
    t=np.arange(len(a))/N
    return shape(a,np.sin(np.pi*.5*np.clip(np.minimum(t/up,(t[-1]-t)/down),0.,1.))**2)
def contour(a,points):
    xp,yp=zip(*points)
    return shape(a,amp(np.interp(np.arange(len(a))/N,xp,yp)))
def rmsset(a,v):return a*amp(v)/max(1.e-9,rms(a))
def pk(a,v):return a*amp(v)/max(1.e-9,abs(a).max())
def filt(a,lo,hi,order=2):
    return sg.sosfilt(sg.butter(order,[lo,hi],btype='bandpass',output='sos',fs=N),a,axis=0)
def mono(a):return a.mean(axis=1) if a.ndim>1 else a
def pan(a,x=0.):
    x=np.clip(x,-1,1)
    if a.ndim==1:a=np.column_stack((a,a))
    return a*np.array([np.sqrt(1-x),np.sqrt(1+x)])
def peak_guard(a,dbtp=-3):
    # Fast linked lookahead, then check reconstruction on a four-times grid.
    pk0=maximum_filter1d(abs(a).max(axis=1),n(.012)+1,origin=-n(.003),mode='nearest')
    use=20*np.log10(np.maximum(pk0/amp(dbtp),1.))
    ramp=np.arange(len(a))*(6./n(.075))
    hold=np.maximum.accumulate(use+ramp)-ramp
    a=shape(a,amp(-uniform_filter1d(hold,n(.003),mode='nearest')))
    ceiling=np.max(abs(sg.resample_poly(a,4,1,axis=0)))
    return (a*min(1.,amp(dbtp)/max(ceiling,1.e-9)))
def bus(s):return np.zeros((n(s),2))
def lay(buf,a,t,level=0,lr=0):
    f=n(t);l=min(len(buf)-f,len(a))
    if l>0:buf[f:f+l]+=pan(a[:l],lr)*amp(level)
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
files={}
def read(f):
    a,h=sf.read(f)
    files[f.relative_to(src).as_posix()]=sha(f)
    if h!=N:a=sg.resample_poly(a,N,h,axis=0)
    return a
def sound(k):return read(lib/f'S_PS_{k}.wav')
def stretch(a,r):
    return sg.resample(a,round(len(a)/r),axis=0)
def noise(t,lo,hi):
    return filt(g.standard_normal(n(t)),lo,hi,3)
def resonant(a,time=.12):
    # Sparse slot echoes on the *transmitting* side. Keep the direct channel tight.
    j=bus(time)
    for t,lev,lr in [(.007,-6,.4),(.014,-5,-.58),(.025,-9,.13),(.043,-11,.38),(.062,-12,-.75),(.098,-15,.22)]:
        j[n(t)]=amp(lev)*np.array([1-lr,1+lr])
    y=sg.fftconvolve(pan(mono(a)),j,axes=0,mode='full')
    return filt(y,212,3710)
def key(t=.064):
    # Relay click and short mute tail. No beeps over dialogue.
    ts=length(t)
    y=noise(t,1560,6840)*np.exp(-ts/.006)
    y+=.23*np.sin(2*np.pi*2060*ts)*np.exp(-ts/.005)
    y+=.15*np.sin(2*np.pi*757*ts)*np.exp(-ts/.009)
    return fade(y,.00037,.012)
def voice(name,dur,start=0.,end=None,speed=1.,bias=0.,variant=0):
    f=d/'Takes'/f'{name}.wav'
    a=read(f)
    spec=json.loads(f.with_suffix('.json').read_text('utf8'))
    assert len(a)==round(spec['frames']*N/spec['rate'])
    if name=='01/BaseAlert':
        # Trim 336 ms in the silent gap, keeping the final syllable and
        # leaving 144 ms for the room tail. Preserve the actor's pitch.
        a=np.concatenate((fade(a[:n(2.357)],.001,.009),fade(a[n(2.693):],.01,.001)))
    a=stretch(fade(a[n(start):n(end) if end else None],.009,.016),speed)
    # Very small helmet reflections and press-to-talk static leave most of the voice centred.
    src1=filt(a,124,8580)
    y=.72*src1+.39*filt(src1,340,5390)+.20*filt(src1,1700,3770)
    env=uniform_filter1d(y*y,n(.023),mode='constant')
    env=np.sqrt(np.maximum(1.e-10,env))
    ctrl=np.clip((.073/np.maximum(env,.011))**.51,.44,2.00)
    y=y*uniform_filter1d(ctrl,n(.011))
    y=np.tanh(y*4.42)
    y=filt(y,126,7320)+.068*filt(y,333,4660)
    y=rmsset(y,-16.22+bias)
    mix=bus(dur)
    assert len(y)+n(.022)<len(mix),(name,len(y),len(mix))
    lay(mix,y,.028,0.,variant*.047)
    lay(mix,resonant(y),.028,-20.,-.06*variant)
    lay(mix,pk(key(),-24.3),.001,0.,.15)
    lay(mix,pk(key(),-30.),dur-.078,0.,-.19)
    rf=noise(dur,2140,5720)
    rf=contour(rf,[(0,3),(.052,-1),(.176,-9),(dur-.143,-8.4),(dur-.08,1),(dur,-12)])
    lay(mix,rmsset(fade(rf,.006,.017),-45.5),0,0,.15*variant)
    lay(mix,pk(key(),-32.),.02,0.,-.29)
    return peak_guard(fade(mix,.002,.014),-3.37)
def alarm():
    old=sound('Reel21')
    # Keep the shipped arrival, actor line and mechanical movement intact.
    # The film's independent non-dialogue stems differ from the game by 15 ms at the end.
    tail=read(d/'Audio/Work/21_Music.wav')+read(d/'Audio/Work/21_Effects.wav')
    tail=np.pad(tail,((0,len(old)-len(tail)),(0,0)))
    buf=old.copy()
    i=n(4.03);j=n(4.234);k=n(7.97);l=n(8.215)
    mask=np.interp(np.arange(len(old)),[i,j,k,l],[0,1,1,0])
    buf+=shape(tail*amp(1.71)-old,mask)
    # This mic take has an audible startled inhalation before the first phrase.
    alert=voice('02/AttackB',3.739,start=.269,speed=.987,variant=1)
    lay(buf,alert,4.265,.12)
    # A low mechanical scrape pans in before the shouted warning. Maintain the existing score.
    knock=stretch(filt(sound('HullShock'),44,1450),.795)
    lay(buf,pk(knock,-15.8),3.791,0,-.49)
    lay(buf,pk(stretch(knock,1.27),-19.5),6.534,0,.57)
    return peak_guard(buf,-2.33)
def stats(x):
    return {'frames':len(x),'seconds':round(len(x)/N,6),'rms_db':round(db(rms(x)),2),
            'peak_dbtp':round(db(np.max(abs(sg.resample_poly(x,4,1,axis=0)))),2),
            'lr_correlation':round(float(np.corrcoef(x.T)[0,1]),3)}
def write(k,a):
    f=out/f'S_PS_{k}.wav'
    sf.write(f,a,N,subtype='PCM_16')
    x,s=sf.read(f);assert len(x)==len(a) and s==N and x.shape[1]==2
    m=stats(x)
    assert m['peak_dbtp']< -1.8
    print(k,m,flush=True)
    return dict(m,sha256=sha(f),loop=k.endswith('Bed'))
def main():
    from score import score, provenance
    sounds={
        'VoiceBaseAlert':voice('01/BaseAlert',3.086125,start=.036,variant=1),
        'Reel21':alarm(),
        'VoiceTakeover':voice('01/Takeover',1.737,speed=.967,variant=1),
        'VoiceFrontReady':voice('03/WaveOneA',1.88,speed=.968,variant=-1),
        'VoiceFrontFlank':voice('01/WaveTwo',1.72,speed=.977,variant=1),
        'FrontPulseBed':score(),
    }
    result={k:write(k,x) for k,x in sounds.items()}
    (R/'Mix.json').write_text(json.dumps(dict(source_files=files,orchestral=provenance(),prints=result),ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':main()
