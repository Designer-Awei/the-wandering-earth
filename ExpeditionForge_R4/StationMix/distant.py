"""Verify that gun cues called by a live formation can also be detected in the master."""
from listen import *
def fleet(tag):
    m,r,x=checked(tag);hz=m['hz'];y=probe.wrk(x)
    probe.received=signal
    probe.cue.cache_clear()
    sources={}
    for i,(off,index)in enumerate(zip(r['group_leads'],[0,1,2,3,4,5,6,7,8,11,13,16,20,22,25,28,31])):
        key=('Volley'if index<8 else 'Burst')+('1'if i<4 or 8<=i<=12 else '2')
        sep=5.34+index*.17 if index<8 else 1.94+.715*(index%5)
        for j in range(1,48):
            t=j*sep-off
            if not 14.<t<48.:continue
            step=math.ceil(t*hz-.0001)
            pitches=[1.+.096*math.sin(off*3.53+(step+f)/hz)for f in (0,1,-1)]
            found=probe.match(y,key,t,.215,tuple(pitches),(0.,.212))
            if found['corr']>.205:
                found['emitter']=index
                sources.setdefault(key,[]).append(found)
    for k,rows in sorted(sources.items()):
        best=max(rows,key=lambda v:v['corr'])
        print(k,len(rows),'best',best['seconds'],best['corr'],best['gain'])
    dump(D/'Analysis'/(tag+'-guns.json'),sources)
    assert all(v in sources for v in ('Burst1','Burst2','Volley1','Volley2'))
if __name__=='__main__':fleet(sys.argv[1])
