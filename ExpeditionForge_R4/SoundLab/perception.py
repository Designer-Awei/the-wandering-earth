"""Local render QA. SenseVoice is used only for review, never in packaged audio."""
from pathlib import Path
import sys, json, re, csv, os
from cast import matrix,D,S
import numpy as np, soundfile as sf, soxr
def sound(path):
    x,sr=sf.read(str(path),always_2d=True,dtype='float32')
    return x.mean(axis=1),sr
def recognizer():
    import sherpa_onnx
    # Windows sherpa DLLs may treat non-ASCII absolute paths as ANSI. Paths are relative to SoundLab.
    root=os.path.relpath(str(D/'Checkpoint/Sense'),str(Path.cwd()))
    return sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=root+'/model.int8.onnx',tokens=root+'/tokens.txt',language='zh',
        use_itn=False,num_threads=2,provider='cpu',debug=False)
def transcribe(model,y,sr):
    t=soxr.resample(y.astype('float32'),sr,16000)
    x=np.pad(.8*t/(1e-6+np.max(abs(t))),(1840,2480))
    stream=model.create_stream()
    stream.accept_waveform(16000,x)
    model.decode_stream(stream)
    return stream.result.text.strip(),getattr(stream.result,'emotion',''),getattr(stream.result,'timestamps',[])
def scan(take):
    m=recognizer();stats=[]
    for k,cfg in matrix.items():
        p=D/'Takes'/take/(k+'.wav') if take!='UE' else S/('S_PS_Voice'+k+'.wav')
        if not p.exists():continue
        y,s=sound(p)
        text,emotion,ts=transcribe(m,y,s)
        print(k, round(len(y)/s,2),emotion,text,flush=True)
        stats.append(dict(k=k,asr=text,target=cfg['text'],emotion=emotion,ts=list(ts),seconds=round(len(y)/s,4)))
    (D/'Notes'/('transcription-'+take+'.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':
    for take in sys.argv[1:]:scan(take)
