from cast import D,S,REF
from pathlib import Path
import csv, sys, json
import numpy as np,soundfile as sf
import pyloudnorm as loud
from scipy import signal
def db(x):return 20*np.log10(np.maximum(1e-8,x))
def rms(x):return np.sqrt(np.mean(x*x))
def report(f,deep=False):
    info=sf.info(str(f))
    a,r=sf.read(str(f),always_2d=True,dtype='float32')
    key=f.stem.removeprefix('S_PS_')
    secs=len(a)/r
    x=a.mean(axis=1)
    crest=db(np.max(abs(x))/max(rms(x),1e-10))
    c=rms(x)/(rms(a)+1e-8)
    m=loud.Meter(r)
    lu=m.integrated_loudness(np.pad(a,((0,max(0,int(r*.404)-len(a))),(0,0))))
    peak=db(np.max(abs(a)));rms_db=db(rms(a))
    v=dict(key=key,sec=round(secs,5),sr=r,ch=info.channels,subtype=info.subtype,peak=round(float(peak),2),rms=round(float(rms_db),2),
        LUFS=round(float(lu),2),mono_loss=round(float(db(c)),2),crest=round(float(crest),2))
    if deep:
        tp=max(np.max(abs(signal.resample_poly(a[n:n+r*2],4,1,axis=0))) for n in range(0,len(a),r*2))
        v.update(tp=round(float(db(tp)),2))
        fs,p=signal.welch(x,fs=r,nperseg=min(4096,len(x)))
        for low,hi in [(10,55),(55,130),(130,280),(280,850),(850,2200),(2200,5400),(5400,14000),(14000,22000)]:
            v[str(low)]=round(float(10*np.log10(np.sum(p[(fs>=low)&(fs<hi)])/(np.sum(p)+1e-20)+1e-9)),1)
    return v
def write(folder,tag,deep=False):
    rows=[report(f,deep)for f in sorted(folder.glob('*.wav'))]
    with (D/'Notes'/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(len(rows),tag)
if __name__=='__main__':
    write((REF/'Art/Sound' if 'Old' in sys.argv else S),sys.argv[1],'deep' in sys.argv)
