"""Match actual game screenshots against every frame of the shipping reel, not just MediaPlayer time."""
from pathlib import Path
import cv2,numpy as np,json,sys,hashlib
from PIL import Image
C=Path(__file__).resolve().parent;TESTS=C/'Playtests'
def key(p):return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
def read(p):return json.loads(p.read_text(encoding='utf8'))
def small(img):
    h,w=img.shape[:2]
    dw=min(w,int(h*1920/816));dh=min(h,int(w*816/1920))
    x0=(w-dw)//2;y0=(h-dh)//2
    region=img[y0:y0+dh,x0:x0+dw]
    return cv2.resize(region,(80,34),interpolation=cv2.INTER_AREA).astype('f')
def video(path):
    cache=C/'Cache'/('grid'+key(path)+'.npy')
    if not cache.exists():
        cap=cv2.VideoCapture(str(path))
        assert cap.isOpened()
        result=[]
        while True:
            ok,pic=cap.read()
            if not ok:break
            result.append(small(pic))
        cap.release()
        assert len(result)in (1056,1296,3240),len(result)
        np.save(cache,np.stack(result))
    return np.load(cache)
def measure(test,src):
    base=video(src)
    fps=60 if len(base)==3240 else 24
    out=TESTS/test
    p=read(out/'launch.json')
    frames=sorted((out/'Frames').glob('C*.png'))
    details=[]
    for shot in frames:
        y=cv2.imdecode(np.frombuffer(shot.read_bytes(),np.uint8),1)
        v=small(y)
        t=int(shot.stem[1:])/p['fps']
        diff=np.mean(abs(base-v[None,:,:,:]),axis=(1,2,3))
        j=int(np.argmin(diff))
        score=float(np.corrcoef(v.flatten(),base[j].flatten())[0,1]) if v.std()>.5 and base[j].std()>.5 else 0.
        details.append(dict(frame=shot.stem,capture=t,source=j/fps,error=round(float(diff[j]),3),mean=round(float(v.mean()),2),
            expected=round(float(base[j].mean()),2),detail=round(float(v.std()),2),correlation=round(score,4)))
    (out/'match.json').write_text(json.dumps(details,indent=1),encoding='utf8')
    print(' t(s) source   mean    expected    err   corr')
    for d in details:
        print('%5.2f  %5.2f  %6.1f  %7.1f  %6.2f  %.4f'%tuple(d[k]for k in ('capture','source','mean','expected','error','correlation')))
def sheet(test,columns=3,w=386,indices=None):
    folder=TESTS/test
    frames=sorted((folder/'Frames').glob('C*.png'))
    if indices is not None:frames=[frames[i]for i in indices]
    if not frames:return
    with Image.open(frames[0])as pic:h=round(pic.height/pic.width*w)
    sheet=Image.new('RGB',(columns*w,h*((len(frames)+columns-1)//columns)))
    for j,item in enumerate(frames):
        with Image.open(item)as pic:sheet.paste(pic.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(j%columns*w,j//columns*h))
    sheet.save(folder/'contact.jpg',quality=93)
if __name__=='__main__':
    case=sys.argv[1]
    measure(case,C/('Review/Offline'if 'offline'in sys.argv else 'Delivery'if 'v1'in sys.argv else 'Delivery/B4' if 'v2'in sys.argv else 'Delivery/Glide' if 'glide'in sys.argv else 'Delivery/Blue')/'PS_Afterlight.mp4')
    sheet(case)
