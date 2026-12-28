"""Exact foot and tread triangles for the revised boot path on the measured body anchor."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_shellgate import *
DST=Q/'Corrections/Boot'
def check(k):
    test=Replay(k);s=Project(parts=tuple(GROUPS[:2]),zones=('boot_l','boot_r'),faces=True)
    hardware=Hardware();targets=['Pedestal','Gimbal','LiftBar'];faces=s.t.tolist()
    source=np.load(DST/(k+'.npz'));ix={int(t):i for i,t in enumerate(source['ix'])}
    a,b=source['T'],source['U']
    ids=[i for i,x in enumerate(test.rows)if x['RideStage']==1]
    overlap=[]
    for i in ids:
        x=test.rows[i];T,U,h=test.at(i)
        if i in ix:T,U=a[ix[i]],b[ix[i]]
        v=s.animate((T,U,h));tree=build(v,faces)
        for n in targets:
            c=hardware.get(n,x,v)
            if c is None:continue
            bad=c.overlap(tree)
            if not bad:continue
            dd=np.array([m for _,m in bad])
            overlap.append([int(i),round(x['Settling'],4),n,len(bad),cmworld(v[s.t[dd]].mean((0,1)))])
    report=dict(sample=k,mode='authoring replay, replacing eight left-leg bones for the changed part only',poses=len(ids),triangles=len(faces),targets=targets,hits=overlap)
    print(report,flush=True);save(DST/(k+'-boots.json'),report)
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]or ['Team_Main30','Team_Main60','pose60']:check(k)
