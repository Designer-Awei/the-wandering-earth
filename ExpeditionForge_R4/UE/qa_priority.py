"""Cross the airlock, defeat 4+5, attack only the three shield arrays and reactor.
Any guards not hit by collateral fire must break formation and cease to block the
actual rescue. The filter below affects only the QA aim suggestion list.
"""
import qa_starlane
from sector import *
class Case(qa_starlane.Case):
    def enter(self):
        super().enter()
        self.all_targets=list(self.actors)
        self.defenders=[t for t in self.actors if get(t,'Squadron')==3 and get(t,'Design')==3]
        self.report['departures']=self.departs=[]
        self.seen=None
        assert len(self.defenders)==3
    def summary(self):
        a=self.actors
        try:
            self.actors=self.all_targets
            super().summary()
        finally:self.actors=a
    def frame(self,n,t):
        p=self.p;wave=get(p,'RaidWave')
        self.actors=[q for q in self.all_targets if q not in self.defenders]
        if wave>=3:
            sample=[[int(get(a,'WingSlot')),get(a,'Dormant'),get(a,'Exhausting'),get(a,'Targetable'),a.get_actor_enable_collision(),a.is_actor_tick_enabled(),get(a,'Discharges')]for a in self.defenders]
            if self.seen!=sample:self.departs.append([n,round(t,3),wave,sample]);self.seen=sample
        complete=super().frame(n,t)
        if complete:
            total=get(p,'OfflineCount')
            left=[a for a in self.defenders if not get(a,'Dormant')]
            self.checks.update(bypassed=13<=total<16,allAccounted=total+len(left)==16,
                retreat=len(left)>0 and all(get(a,'Exhausting') and not get(a,'Targetable')and not a.is_actor_tick_enabled()and not a.get_actor_enable_collision() for a in left),
                unlocked=get(p,'ShieldLoss')==3 and get(p,'FleetOver'),safe=get(p,'Rescued') and get(p,'Reentered') and get(p,'AtReturn'))
            assert all(self.checks.values()),self.checks
        return complete
