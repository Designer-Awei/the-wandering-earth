"""48 kHz source and master boundaries shared by the music, fleet and recoil assets."""
from pathlib import Path
import csv,os,sys,hashlib,json,math
from functools import lru_cache
D=Path(__file__).resolve().parent;B=D.parent
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,str(B/'Bastion/Sound'))
from carrier import *
from carrier import used,legal,verified
DRY=D/'Wav';META=D/'Meta'
for f in DRY,META:f.mkdir(exist_ok=True)
def dump(f,x):
    f.write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')
def raw(k,tm,d,r=1.,hp=0,lp=0,fin=.001,fout=.04,side='mid',flip=False):
    if k not in (1023,3008,3006,3115,3181):
        return rec(k,tm,d,r,hp,lp,fin,fout,side=side,flip=flip)
    path='Sources/BigSoundBank/%04d.wav'%k
    if path not in verified:
        f=HOME/path;att=load_json(f.with_suffix('.wav.meta.json'))
        doc=HOME/('Index/Public/bsb%04d.html'%k)
        assert att['source'].endswith('s%04d.html'%k) and att['sha256']==hexsum(f)
        assert 'CC0 (public domain): Free and royalty-free' in doc.read_text('utf8')
        assert hexsum(doc)==load_json(doc.with_suffix('.html.meta.json'))['sha256']
        legal[path]=['现场录音',path,'Joseph SARDIN','CC0',att['source'],att['sha256'],hexsum(doc)]
        MARKS[str(k)]={'path':path}
    return rec(k,tm,d,r,hp,lp,fin,fout,side=side,flip=flip)
def emit(key,x,label,lu,ceiling,gain,loop=False,bus='effects'):
    assert x.ndim in (1,2) and np.isfinite(x).all() and SR==48000
    if not loop:x=fade(x,.00035,.027)
    x=clip(x,lu,ceiling,.84,loop)
    name='S_OR_'+key
    dest=DRY/(name+'.wav')
    sf.write(dest,np.rint(x*32768).clip(-32768,32767).astype('int16'),SR,subtype='PCM_16')
    x,s=sf.read(dest)
    assert s==SR and truepeak(x)<.999
    sources={k:{'author':legal[k][2],'license':legal[k][3],'source':legal[k][4],'sha256':legal[k][5],
                'slices':v} for k,v in sorted(used.items())}
    used.clear()
    data=dict(key=key,name=name,file=dest.name,description=label,gain=gain,loop=loop,bus=bus,
          channels=x.shape[1] if x.ndim==2 else 1,frames=len(x),seconds=len(x)/SR,
          lufs=round(loudness(x),3),true_dbtp=round(float(db(truepeak(x))),3),
          rms_db=round(float(db(rms(x))),3),sha256=hexsum(dest),sources=sources)
    dump(META/(key+'.json'),data)
    print(key,data['seconds'],data['lufs'],data['true_dbtp'],flush=True)
def center_low(x,hz):
    if x.ndim<2:return x
    sides=band(.5*(x[:,0]-x[:,1]),hz,0,3)
    return stereo(mono(x))+np.column_stack([sides,-sides])
def summary():
    rows=[load_json(f) for f in sorted(META.glob('*.json'))]
    assert len(rows)==len(set(r['name'] for r in rows))
    for r in rows:assert hexsum(DRY/r['file'])==r['sha256']
    dump(D/'Cues.json',[{k:x for k,x in r.items() if k!='sources'}for r in rows])
    print('Prepared',len(rows),round(sum(r['seconds']for r in rows),1),'seconds')
if __name__=='__main__':summary()
