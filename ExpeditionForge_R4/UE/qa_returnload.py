"""Revisit the bay at native spawn. Observe the real transferred pod and geometry."""
from qa_road import *
class Case(qa_raw.Case):
    def enter(self):
        super().enter()
        actors=G.get_all_actors_of_class(self.r.world,u.Actor)
        self.mover=next(a for a in actors if a.get_class().get_name()=='BP_PS_Convoy_C')
    def frame(self,n,t):
        if n<67:return
        p=self.p;q=self.mover
        pod=get(q,'FreightPod');at=xyz1(pod.get_actor_location()) if pod else None
        self.r.doc['battery']=at
        self.checks.update(matched=bool(at and math.dist(at,[12865.,-674.,148.2])<2.5),
              power=bool(get(p,'PowerDocked') and get(q,'FreightReceived')),
              route=get(p,'Chapter')==6 and not get(p,'Driving'),freed=bool(get(q,'FreightDetached')))
        return True
