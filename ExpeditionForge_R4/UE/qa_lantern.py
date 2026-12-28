"""Two legally reachable endings of the orbital interaction. Read-only PIE plus actual player input."""
import os
import qa_bchoice,qa_bastion,qa_apogee
from qa_bastion import *
class Case(qa_apogee.Case):
    point=qa_bchoice.Case.point
    train=qa_bchoice.Case.train
    def enter(self):
        super().enter()
        self.cinema=True
        self.want_core=os.environ.get('R4_DRY_CORE')=='1'
        self.report['want_core']=self.want_core
        self.look=None;self.contact=None;self.target_age=0.
        self.orders=self.report['choices']=[]
        self.press_history=self.report['verifying']=[]
        self.infantry=[a for a in self.troops if not get(a,'Allied')]
        self.done_at=None;self.off=None
    def frame(self,n,t):
        v=lambda k:get(self.p,k);a=lambda k:get(self.node,k);g=lambda k:get(self.cannon,k)
        if v('RaidWave')!=3 and self.done_at is None:
            return qa_bastion.Case.frame(self,n,t)
        self.record(n,t)
        assert not v('Downed') and t<99.,(self.orders,self.timeline[-3:])
        keys={}
        if a('BastionSpent')==5 and g('Strikes')==5:
            if self.done_at is None:self.done_at=n;self.report['dry']=n
            if n==self.done_at+62 and v('OnBastion'):keys['E']=1
            if not v('OnBastion'):
                if self.off is None:self.off=n;self.report['dismounted']=n
                if n-self.off==47:keys['Tab']=1
                if n-self.off>=108:
                    self.report.update(assertions=dict(dismounted=not v('OnBastion'),empty=a('BastionCount')==0,
                        target=((v('ShieldLoss')>=3)==self.want_core),active=not v('FleetOver')and v('RaidWave')==3),
                        ShieldLoss=v('ShieldLoss'),RaidWave=v('RaidWave'),FleetOver=v('FleetOver'))
                    assert all(self.report['assertions'].values()),self.report['assertions']
                    return True
        elif a('BastionSpent')<5 and not g('Winding') and not g('InTransit') and v('RaidAge')>2.55:
            if self.want_core and a('BastionSpent')==4:
                points=[obj for obj in self.actors if get(obj,'Squadron')==3 and get(obj,'WingSlot')==6 and get(obj,'Targetable')]
                if points and self.aim(keys,points[0].get_actor_location())<1.41 and a('BastionClass')==4 and a('BastionRunning') and t-self.last_attempt>.42:
                    keys['LeftMouseButton']=1;self.last_attempt=t
            else:
                self.train(keys,n,t,6)
        self.select(n,keys)
