"""The 54-second release. The 44-second version and the two negatives remain untouched."""
import edit,sys,json
import numpy as np,cv2
from edit import C
from pathlib import Path
old=edit.negative
RELEASE=C/'Delivery/B4'
WIRE=C/'Negative/B4Cinema/wire'
MASTER='Afterlight_B4.mp4'
FRAMES=1296
def raw(p):
    y=cv2.imdecode(np.frombuffer(p.read_bytes(),np.uint8),cv2.IMREAD_COLOR)
    assert y is not None
    return y
def trans(x,y,j,a,b):
    w=edit.smooth(a,b,j)
    return np.clip(np.rint(np.sqrt((1.-w)*np.square(x.astype('f'))+w*np.square(y.astype('f')))),0,255).astype('u1')
def roll(name,j):
    if j<521:return old(name,j)
    if j>=852:return old(name,j-240)
    hero=raw(WIRE/('%05d.png'%j))
    if j<531:
        kiln=raw(C/'Negative/Aperture01/engine'/('%05d.png'%j))
        return trans(kiln,hero,j,521,530)
    if j>844:return trans(hero,old(name,j-240),j,844,851)
    return hero
def setup():
    edit.FRAMECOUNT=FRAMES
    edit.DELIVERY=RELEASE
    edit.HQ=MASTER
    edit.MOVIE='VisionWithB4.mp4'
    edit.negative=roll
def continuity():
    neg=json.loads((WIRE/'meta.json').read_text('utf8'))
    assert neg['width']==3840 and neg['quality']==2
    assert all(edit.digest(C/k)==v for k,v in neg['src'].items())
    metadata={x['index']:x for x in map(json.loads,(WIRE/'metadata.jsonl').read_text('utf8').splitlines())}
    assert set(metadata.keys())==set(range(521,852))
    bright=np.array([metadata[j]['light']for j in range(521,852)])
    cuts=np.maximum(0,abs(np.diff(bright)))
    top=[(int(j)+521,round(float(cuts[j]),3))for j in np.argsort(cuts)[-10:]]
    pairs={}
    for j in [521,526,530,844,846,849,851]:
        a=raw(WIRE/('%05d.png'%j))[::4,::4].astype('f')
        b=(raw(C/'Negative/Aperture01/engine'/('%05d.png'%j))if j<531 else old('Aperture01',j-240))[::4,::4].astype('f')
        pairs[j]=dict(a=round(float(np.mean(a)),2),b=round(float(np.mean(b)),2),mae=round(float(np.mean(abs(a-b))),3))
    print('Largest steps',top)
    print('Dissolve and match',pairs)
    assert pairs[851]['mae']<2.8 and pairs[526]['mae']<9.
    (RELEASE/'Continuity.json').write_text(json.dumps(dict(peaks=top,cuts=pairs,samples=len(bright)),indent=1),encoding='utf8')
def run():
    setup()
    for opt in sys.argv[1:]:
        if opt=='continuity':continuity()
        elif opt in ('both','game','master'):edit.encode('Aperture01',opt)
        elif opt=='dub':edit.dub()
        elif opt=='check':
            import picturelock as qc
            qc.CHECK=C/'Review/QC_B4'
            qc.approval()
        else:raise ValueError(opt)
if __name__=='__main__':run()
