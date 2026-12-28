"""Extract orchestral cues from the original scene compositions, without importing the R3 director.
Only the five instrumental functions are read. There is no direct call into old audio output code.
"""
from pathlib import Path
import importlib.util,ast,hashlib,json,sys,os
import numpy as np, soundfile as sf
from cast import D,REF,S,reels
from bench import SR,N,exact,peak,loudness
src=REF/'Editorial'
target=D/'Cache/Reels'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def score_library():
    name='expedition_score'
    spec=importlib.util.spec_from_file_location(name,src/'orchestra.py')
    orchestra=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(orchestra)
    orchestra.AUD=S
    def prevent(*a,**kw):raise RuntimeError('read-only score assets')
    orchestra.out=prevent
    env={k:v for k,v in vars(orchestra).items()if not k.startswith('_')}
    def stems(m,b,vo=None,end=.24):
        return m.mix(.297,11370.,3.617),b.mix(.096,13840.,1.078),end
    env.update(voice=lambda *a,**k:None,blend=stems)
    text=(src/'scenes.py').read_text('utf8')
    named=('call','alarm','petal','ignite','depart')
    library=ast.Module(body=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name in named],type_ignores=[])
    assert len(library.body)==len(named)
    exec(compile(library,'scenes.py [score functions]','exec'),env)
    return env
def fingerprint():
    indices={'orchestra':sha(src/'orchestra.py'),'composition':sha(src/'scenes.py')}
    for f in sorted((src/'Score/Instruments').glob('*.wav')):
        indices[f.name]=sha(f)
    for k in 'WhiteoutBed HaulerBed Wipe Hiss Latch Start Seat Impulse SuitFold SuitKnock Land D17Stamp Free Ratchet'.split():
        f=S/('S_PS_'+k+'.wav')
        indices[f.name]=sha(f)
    return indices
def print_scores():
    target.mkdir(parents=True,exist_ok=True)
    env=score_library()
    index=fingerprint()
    for reel,fn in [(11,env['call']),(21,env['alarm']),(31,env['petal']),(71,env['ignite']),(72,lambda:env['depart'](16.4)),
                  (710,lambda:env['ignite'](True)),(720,lambda:env['depart'](298/24))]:
        music,props,end=fn()
        total=N(reels[reel][2])if reel in reels else 2000*reels[reel//10][1]
        assert len(music)==total and len(props)==total,(reel,total,len(music),len(props))
        for part,data in [('Score',music),('Foley',props)]:
            assert np.isfinite(data).all()
            f=target/f'{reel}_{part}.wav'
            sf.write(str(f),data,SR,subtype='FLOAT')
            print(reel,part,'LU',round(loudness(data),2),'p',round(peak(data),3),flush=True)
    (target/'Fingerprint.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n','utf8')
if __name__=='__main__':print_scores()
