"""Record the pilot entrance mix through the same two hatch operations as the D3D12 run."""
from qa_raw import Case as Driver
from core import *
class Case(Driver):
    def enter(self):
        super().enter()
        assert HZ==30
        self.aim={}
        self.cues=read(B/'QA/ChamberDeck.json')
        self.path=self.r.doc['passage']=[]
    def frame(self,n,t):
        for i,k,v in self.cues:
            if i==n:
                if v is None:self.aim.pop(k,None)
                else:self.aim[k]=v
        self.select(n,dict(self.aim))
        v=lambda k:get(self.p,k)
        self.path.append([n,v('PreviousLockX'),v('InnerClear'),v('OuterClear'),v('Checkpoint'),v('VoiceCode')])
        if n>=821:
            self.checks.update(inner=max(q[2] for q in self.path)>.999, outer=max(q[3]for q in self.path)>.999,
                crossed=v('PreviousLockX')>1200, sealed=v('InnerClear')<.0001 and v('OuterClear')<.0001,
                separate=not any(min(q[2],q[3])>.001 for q in self.path))
            return True
