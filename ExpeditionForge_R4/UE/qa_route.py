"""Complete each objective by regular character input, without teleporting or editing live state."""
from core import *
from sites import *
class Case:
    def __init__(self,r):self.r=r;self.snap=[];self.order=[];self.fault=[];self.stopped=False;self.exited=False
    def enter(self):
        self.p=self.r.pawn;self.space=MAP.endswith('Drift');self.r.drive()
        self.r.doc.update(Split=self.snap,Steps=self.order,Errors=self.fault)
        self.r.doc['kind']=get(self.p,'InSpace');self.r.doc['field']=get(self.p,'InField')
        self.best=0.;self.lastmax=0.;self.prevstage=-1;self.thrown=False;self.minhp=100.
        self.failure=ARG.startswith('lose')
    def frame(self,n,t):
        r=self.r;a=self.p
        def v(k):return get(a,k)
        stage=v('Checkpoint');xyz0=a.get_actor_location();h=v('Life');self.minhp=min(h,self.minhp)
        dest=v('TargetSpot');vel=v('Inertia');distance=math.dist(xyz(dest),xyz(xyz0))
        if n==4:
            assert v('InField') and self.space==v('InSpace')
        def result(reason):
            return [n,round(t,2),reason,[round(z,2)for z in xyz(xyz0)],stage,round(v('ObjectiveRange')),round(v('Interact'),2),round(h,2),round(v('DriftSpeed'),1),v('CanSync'),round(v('RailPosition'),1)]
        if stage!=self.prevstage:
            self.order.append(stage);self.snap.append(result('change'));self.prevstage=stage
        if n%int(HZ*2)==0:self.snap.append(result('progress'))
        if v('Downed')or v('Delivered')or t>72.:
            r.drive('');self.snap.append(result('end'))
            r.doc.update(complete=v('Delivered'),down=v('Downed'),life=h,disabled=v('OfflineCount'),hits=v('Dings'),minlife=self.minhp)
            if self.failure:assert v('Downed') and not v('Delivered')and v('Dings')>2
            else:
                assert v('Delivered')and not v('Downed'),self.snap[-1]
                assert self.order==list(range(4 if self.space else 6)),self.order
                assert v('TotalPulses')==0
            return True
        if n<6:return
        take=[]
        if self.failure:
            if n==8:take=['Pulse','pPulse']
            if self.space:take.append('Brake')
            r.drive(' '.join(take),0.,-1. if not self.space and .35<t<1.65 else 0.);return
        if self.space:
            delta=dest-xyz0
            speed=v('DriftSpeed')
            if distance<273.:
                take.extend(['Use','Brake']);r.drive(' '.join(take))
            elif distance<334. and speed>203.:r.drive('Brake')
            else:
                d=math.sqrt(delta.x**2+delta.y**2+delta.z**2)
                desired=min(495.,.92*d)
                w=[min(1.,max(-1.,(s1*desired/d-s2)*.015))for s1,s2 in zip(xyz(delta),xyz(vel))]
                if w[2]>.11:take.append('Rise')
                if w[2]<-.11:take.append('Low')
                r.drive(' '.join(take),w[0],w[1])
        else:
            if n==8:take+=['Tap','Use']
            if stage in (2,4):take.append('Use')
            wanted=v('RailPosition')-206.
            delta=wanted-xyz0.x
            ahead=1. if delta>25. else (-.54 if delta<-49. else 0.)
            if 'scatter'in ARG and stage in (1,3):
                goal=187.*math.sin(t*1.37)
                right=1. if goal-xyz0.y>25. else -.96 if goal-xyz0.y<-30. else 0.
            else:right=0.
            r.drive(' '.join(take),ahead,right)

