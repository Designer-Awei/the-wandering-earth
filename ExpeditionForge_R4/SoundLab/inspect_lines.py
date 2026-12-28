from perception import *
from pathlib import Path
import hashlib
def session(paths):
    cache=D/'Notes/ASR.json'
    replies=json.loads(cache.read_text('utf8'))if cache.exists()else {}
    updates=[]
    for name in paths:
        root=(D/name).resolve()
        if not root.is_relative_to(D):raise RuntimeError(name)
        for f in sorted(root.glob('*.wav')):
            s=hashlib.sha256(f.read_bytes()).hexdigest()
            entry=f.relative_to(D).as_posix()
            if replies.get(entry,{}).get('sha256')!=s:updates.append((entry,f,s))
    if not updates:return
    r=recognizer()
    for entry,f,s in updates:
        y,sr=sound(f)
        txt,emo,t=transcribe(r,y,sr)
        ana=y[:(len(y)//(sr//100))*(sr//100)].reshape(-1,sr//100)
        power=np.sqrt((ana*ana).mean(axis=1))
        active=np.flatnonzero(power>max(.0015,np.max(power)*.022))
        gap=[(round(float(active[i]/100),3),round(float(active[i+1]/100),3))for i in np.flatnonzero(np.diff(active)>=10)]
        data=dict(asr=txt,emotion=emo,token_times=list(t),seconds=len(y)/sr,start=active[0]/100,end=active[-1]/100,gaps=gap,sha256=s)
        replies[entry]=data
        print(f.stem,round(data['seconds'],3),emo,txt,flush=True)
    cache.write_text(json.dumps(replies,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':session(sys.argv[1:])
