from b4_numeric import *
from b4_observe import sample
from b4_live import *
from b4_fit import getfield
class Head:
    def __init__(self,key='suit60',pitch=.011):
        reel=Replay(key)
        self.s=Project(('SM_PS_Crown',),pitch=pitch)
        self.seq=[]
        for k,clip,a,b in [(3,'Lock',.32,.84),(6,'Release',.28,.978)]:
            indices=[int(i)for i in reel.moving if reel.rows[i]['RideStage']==k and a<reel.rows[i]['SH07']['drive'][k]<b]
            timing=np.asarray([reel.rows[i]['SH07']['drive'][k] for i in indices])
            if not len(timing):continue
            T,U=sample(clip,timing*30.)
            for i,t,x,y in zip(indices,timing,T,U):
                r=reel.rows[i]
                self.seq.append((k,i,t,x,y,location('LiftBar',r)))
    def vertices(self,x,y,yaw=0.,nod=0.):
        a,b=x[6:8];R=BASIS.T@ueR(nod*.39,yaw*.39,0.)@BASIS;S=BASIS.T@ueR(nod*.61,yaw*.61,0.)@BASIS
        return a+R@(b-a)+(self.s.v-REST[7])@(S@R@y[7]).T
    def clear(self,i,nod,yaw=0.):
        k,f,t,x,y,bar=self.seq[i]
        v=self.vertices(x,y,yaw,nod)
        d=getfield('LiftBar').query(v,bar);db=getfield('Gimbal').query(v)
        return d.min()*1000.,db.min()*1000.
if __name__=='__main__':
    g=Head()
    for j,(k,i,t,*_)in enumerate(g.seq):
        if not(610<=i<=623 or 4386<=i<=4406):continue
        ds=[g.clear(j,float(nod))for nod in range(-25,36,5)]
        print(k,i,round(t,3),np.round(np.array(ds)[:,0],0).astype(int),int(min(x[1]for x in ds)))
