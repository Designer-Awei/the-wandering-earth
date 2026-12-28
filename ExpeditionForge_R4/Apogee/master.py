"""Compare actual UE master recordings using matched transients and camera telemetry."""
from pathlib import Path
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]/'StationMix'))
from stems import *
D=Path(__file__).resolve().parent
import native_probe as probe
sys.path.insert(0,str(B/'Bastion/Sound/Live'))
import assess
from assess import fit_speech
def metadata(p):
    if p.name=='RadioReady.json':
        item=load_json(D/'Meta'/p.name)
        return {**item,'text':'五发装填完毕！'}
    return load_json(p)
assess.load_json=metadata
def meter(x):
    def pr(z):return round(float(db(rms(z))),2)
    m=mono(x);side=.5*(x[:,1]-x[:,0])
    return dict(lufs=round(loudness(x),2),peak=round(float(db(truepeak(x))),2),
               rms=pr(x),low=pr(band(m,32,100,4)),body=pr(band(m,100,301,4)),
               front=pr(band(m,301,2300,4)),detail=pr(band(m,2300,11000,4)),
               side=pr(side),LR=[pr(x[:,i])for i in range(2)])
def signal(k):
    own=D/'Wav'/('S_AP_'+k+'.wav')
    if own.exists():return sf.read(own)[0]
    path=DRY/('S_OR_'+k+'.wav')
    return sf.read(path)[0] if path.exists()else received(k)
def loadrec(tag):
    raw=B/'Checks'/(tag+'.json')
    data=load_json(raw)['data']
    f=Path(data['inspection']['soundPath'])
    x,s=sf.read(f)
    assert s==SR and x.shape[1]==2
    return data,f,x
def study(tag):
    new='RefMix'not in tag
    assess.received=signal
    probe.received=signal if new else received;probe.cue.cache_clear()
    r,f,x=loadrec(tag);hz=r['fixed_hz'];y=probe.wrk(x)
    stats=probe.maxpeak(f);print('master',tag,stats)
    shots=[];edges=[]
    for j,row in enumerate(r['activations'],1):
        stamp=row['fired']/hz;impact=row['arrived']/hz
        ant=probe.match(y,'Charge',stamp-1.65,1.16,(1.,),(.287,1.21))
        dep=probe.match(y,'Fire'+str(j),stamp,1.16,(1.,),(0.,.214))
        hit=probe.match(y,'Impact1',impact,1.16,(.967 if new else .937,),(0.,.173))
        second=probe.match(y,'Heavy',impact,1.16,(.956,.971,1.023,1.071) if new else (.959,1.,1.018),(.319,.731))
        t=dep['seconds'];h=hit['seconds']
        err=round((h-t-(impact-stamp))*1000.,2)
        edges.append(t-stamp)
        def segment(a,b):return meter(x[N(a):N(b)])
        measures={'pre':segment(t-1.56,t-.139),'suck':segment(t-.05,t-.003),
                  'fire':segment(t,t+.295),'flight':segment(t,h) if h>t+.1 else {},
                  'report':segment(h,h+.301),'secondary':segment(h+.333,h+1.173),
                  'wake':segment(h+1.19,h+2.11),'bed':segment(t-3.96,t-1.8)}
        print(j,[z['corr']for z in [ant,dep,hit,second]],t,err,'LUFS',[a.get('lufs')for a in measures.values()],'bass',measures['fire']['low'])
        shots.append(dict(number=j,charge=ant,fire=dep,impact=hit,reactor=second,delay_error_ms=err,energy=measures))
    zero=float(np.median(edges))
    voices,curves=fit_speech(x,y,r,hz,zero)
    print('speech (dB above background) ',[(a['key'],a['p50'],a['below_bed'],a['active_bins'])for a in voices])
    motion=[]
    if 'drive_motion' in r:
        for i in range(4):
            stream=[a for a in r['drive_motion']if a[0]==i and a[7] and a[6]>.04]
            if not stream:continue
            runs=[]
            for point in stream:
                if not runs or point[2]-runs[-1][-1][2]>.23:runs.append([])
                runs[-1].append(point)
            for run in runs:
                if len(run)<5:continue
                closest=min(run,key=lambda a:a[3]);pmax=max(run,key=lambda a:a[6])
                def bounds(ix):return [min(a[ix]for a in run),max(a[ix]for a in run)]
                motion.append(dict(leader=i,start=run[0][2],end=run[-1][2],closest_cm=closest[3],pan=bounds(4),
                         pitch=bounds(5),loudest=pmax[2],peak_control=pmax[6],max_drift=max(a[8]for a in run)))
        print('past',len(motion),'on both sides',sum(m['pan'][0]<-.15 and m['pan'][1]>.15 for m in motion))
    out=D/'Analysis';out.mkdir(exist_ok=True)
    data=dict(tag=tag,hz=hz,mix=stats,path=str(f),hash=hexsum(f),offset=zero,shots=shots,
          voices=voices,passes=motion,keys_hash=hashlib.sha256(json.dumps(r['keys']).encode()).hexdigest(),
          checks=r['assertions'],frames=r['frames'])
    dump(out/(tag+'.json'),data)
    return data
if __name__=='__main__':
    for k in sys.argv[1:]:study(k)
