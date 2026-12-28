"""Recut local, published mission recordings. Optional: the edited PCM is shipped.

python sev_recordings.py PATH_TO_ORIGINAL_MP3S
Source MP3s can be named as published, or by source id (N76.mp3, etc.).
Only this optional recut needs soundfile. Nothing is downloaded.
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import resample_poly

ROOT=Path(__file__).resolve().parent
DRY=ROOT.parents[1]/'Resources'/'Audio'/'LFT'/'Comms'
BANK=json.loads((ROOT/'sev_calls.json').read_text(encoding='utf8'))

def cut(folder,out=DRY):
    import soundfile as sf
    sources={}
    for k,r in BANK['sources'].items():
        f=folder/r['url'].split('/')[-1]
        if not f.is_file():
            f=folder/(k+'.mp3')
        if hashlib.sha256(f.read_bytes()).hexdigest()!=r['sha256']:
            raise RuntimeError(f'Archive file differs for {k}, check edit points first')
        x,fs=sf.read(f,always_2d=True,dtype='float32')
        sources[k]=(x.mean(axis=1),fs)
    out.mkdir(parents=True,exist_ok=True)
    for k,r in BANK['clips'].items():
        x,fs=sources[r['source']]
        a,b=round(r['in']*fs),round(r['out']*fs)
        assert 0<=a<b<=len(x), k
        v=resample_poly(x[a:b].astype(float),48000,fs)
        fade=np.sin(np.linspace(0.,np.pi/2,480))**2
        v[:len(fade)]*=fade
        v[-len(fade):]*=fade[::-1]
        # No resynthesis, pitch change, splices inside words or voice filters.
        write(out/(k+'.wav'),48000,np.rint(30000*v/np.max(abs(v))).astype('<i2'))
        print(k,len(v))
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Provide the directory of original recordings')
    cut(Path(sys.argv[1]))
