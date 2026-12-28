import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_touch import *
s=Project(parts=('SM_PS_Yoke',),faces=True)
live=Replay('pose60')
d=np.zeros_like(s.v)
s.layers=[(i,g,w,c+d[i])for i,g,w,c in s.layers]
for i in (410,697,790,1590):
    v=s.animate(live.at(i));tree=build(v,s.t)
    x,t,mi,slots=mesh('Gimbal');h=build(x,t);pairs=np.asarray(tree.overlap(h),int)
    if len(pairs):
        print(i,len(pairs),[(str(slots[i]),int((mi[pairs[:,1]]==i).sum()))for i in np.unique(mi[pairs[:,1]])])
        a=v[s.t[pairs[:,0]]].mean(1)*100*SWAP;a[:,0]=abs(a[:,0])
        print(np.round(np.percentile(a,[0,20,50,80,100],axis=0),2))

