from sector import *
import qa_raw
G=u.GameplayStatics
class Case(qa_raw.Case):
    def enter(self):
        super().enter()
        self.r.doc.update(trail=[])
    def frame(self,n,t):
        hero=self.p;doc=self.r.doc
        v=lambda k:get(hero,k)
        s=v('Checkpoint');p=hero.get_actor_location()
        ks={}
        if not v('CanSync'):
            if p.x>8035.:ks['W']=1.
            elif p.y>-1060.:ks['D']=1.
            if p.x>9045.:ks['LeftShift']=1.
        self.select(n,ks)
        if n%12==1:doc['trail'].append([round(t,2),s,[round(i)for i in xyz(p)],round(v('ObjectiveRange')),v('CanSync'),[round(v('Truck'+k)) for k in ('X','Y')]])
        if v('CanSync')or t>35.:
            self.select(n,{})
            doc.update(exit=v('CanSync'),p=xyz(p),at=s)
            return True
