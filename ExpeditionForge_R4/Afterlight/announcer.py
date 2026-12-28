"""Local 47 dashboard operator, first stage. Run with SoundLab/Runtime. No voice synthesis."""
from pathlib import Path
import sherpa_onnx as s, numpy as np, soundfile as sf, hashlib
from scipy.signal import resample_poly
c=Path(__file__).resolve().parent
m=c/'Cache/UVR-MDX-NET-Voc_FT.onnx'
t=c/'Mix/Sky'
if __name__=='__main__':
    assert hashlib.sha256(m.read_bytes()).hexdigest()=='e411182ce2c53541fefdcc99a8f46f2fe03978eb22038b9497c1d9d95a00fad4'
    x,h=sf.read(t/'Transport.wav',dtype='float32',always_2d=True)
    assert h==48000
    net=s.OfflineSourceSeparation(s.OfflineSourceSeparationConfig(model=s.OfflineSourceSeparationModelConfig(
        uvr=s.OfflineSourceSeparationUvrModelConfig(model=str(m)),num_threads=4,provider='cpu')))
    a=net.process(h,np.ascontiguousarray(x[:h*24].T))
    print('Output',a.sample_rate,len(a.stems))
    for j,stem in enumerate(a.stems.values() if hasattr(a.stems,'values')else a.stems):
        if isinstance(stem,dict):print(list(stem));stem=stem['samples']
        y=np.asarray(stem.data)
        print(j,y.shape,type(stem),str(stem)[:64])
        z=np.mean(y,axis=0)
        if a.sample_rate!=h:z=resample_poly(z,h,a.sample_rate)
        sf.write(t/f'Cabin-{j}.wav',z,h,subtype='FLOAT')
        print([round(20*np.log10(np.std(z[h*i:h*(i+1)])+1e-7),1).item()for i in range(22)])
