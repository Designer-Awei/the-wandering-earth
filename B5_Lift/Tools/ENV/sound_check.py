"""Check event times against the game's offline stereo mix. Run with desktop Python."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import correlate,resample_poly

SRC=Path(__file__).resolve().parents[2]/'Resources'/'Audio'/'LFT'
def load(path):
    rate,data=read(path)
    assert rate==48000 and data.ndim==2 and data.shape[1]==2, (rate,data.shape)
    x=data.astype('f')/32768.
    return x,resample_poly(x.mean(axis=1),1,6).astype('f')
def report(mix,trace):
    log=json.loads(trace.read_text())
    wave,mono=load(mix)
    sr=8000
    def start(stage,f=0.):
        if f:
            a=next(e for e in log['samples'] if e['time']>=f)
            return a['t']-(a['time']-f)/.76
        return next(t for s,t,*_ in log['stages'] if s==stage)
    data=dict(seconds=round(len(mono)/sr,4),channels=wave.shape[1],
            peak_dBFS=round(float(20*np.log10(np.max(abs(wave)))),3),events={})
    for name,target in [('Settle',start(1)),('Buckle',start(3)),('Departure',start(4)),('Transfer',start(4,11.)),('Berth',start(4,27.))]:
        _,cue=load(SRC/('S_LFT_'+name+'.wav'))
        acc=correlate(mono,cue,mode='full',method='fft')
        k=np.argmax(acc)-len(cue)+1
        if k<0:raise ValueError('Offset: '+str(k))
        observed=mono[k:k+len(cue)]
        cue=cue[:len(observed)]
        score=np.dot(observed,cue)/(np.linalg.norm(observed)*np.linalg.norm(cue)+1.e-8)
        data['events'][name]=dict(expected=round(target,4),detected=round(k/sr,4),delta_ms=round((k/sr-target)*1000,2),match=round(float(score),4))
    data['pass']=bool(data['peak_dBFS']<-.5 and all(i['match']>.52 and abs(i['delta_ms'])<135 for i in data['events'].values()))
    print(json.dumps(data,indent=1))
    (trace.parent/'mix_check.json').write_text(json.dumps(data,indent=1)+'\n')
    return data
if __name__=='__main__':
    data=report(Path(sys.argv[1]),Path(sys.argv[2]))
    if not data['pass']:raise SystemExit(1)
