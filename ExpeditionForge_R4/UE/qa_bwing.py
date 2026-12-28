"""One early round against a real escort or one late round against the first ship.
Leave the other rounds unused and complete the rescue with personal weapons.
No actor writes and no key not available to the player."""
import qa_bastion,qa_starlane
from qa_bastion import *
class Case(qa_bastion.Case):
    wave_limit=106.
    journey_limit=216.
    def enter(self):
        super().enter()
        self.late=ARG.lower().startswith('late')
        self.detach=False;self.pending=None
    def frame(self,n,t):
        v=lambda k:get(self.p,k);a=lambda k:get(self.node,k)
        self.record(n,t)
        if not v('Downed') and not self.detach and v('Checkpoint')==7:
            kc={}
            assert v('TimeOutside')<35.,self.timeline[-4:]
            if not v('OnBastion'):
                if a('BastionSpent')==1:self.detach=True
                else: self.operate(n,t,kc)
            elif a('BastionSpent')==0:
                q=v('RaidAge')
                if not self.late:
                    chosen=(2,3,1,4)[int(max(q-4.,0.)/1.62)%4]
                    foe=next((o for o in self.actors if get(o,'Squadron')==1 and get(o,'WingSlot')==chosen and get(o,'Targetable')),None)
                    pos=foe.get_actor_location() if foe else None
                else:pos=a('VanguardHotspot') if a('VanguardOpen') else None
                if pos and v('BastionAge')>.89 and not a('BastionCharging'):
                    err=self.aim(kc,pos)
                    if err<.72 and a('BastionRunning') and a('BastionClass')==(1 if self.late else 2) and q>(21.18 if self.late else 4.15):
                        kc['LeftMouseButton']=1
            elif a('BastionElapsed')>1.91 and not v('BastionLeaving'):kc['E']=1
            self.select(n,kc)
            if not self.detach:return
        end=qa_starlane.Case.frame(self,n,t)
        if end:
            result=self.report['assertions']
            result.update(
                one=a('BastionCount')==plan.LIMIT-1 and a('BastionStrikes')==a('BastionSpent')==len(self.shots)==1,
                real_contact=self.shots[0]['type']==(1 if self.late else 2)and (a('VanguardSunk')==1 if self.late else a('BastionDrones')>=1),
                passenger=v('AtReturn') and v('Rescued') and v('Reentered'),
                weapons=v('TotalPulses')>0 and v('TotalHits')>0 and v('FleetOver') and v('ShieldLoss')==3,
                fleet=13<=v('FleetScore')==v('OfflineCount')<=16 and v('BastionCredited')==a('BastionDrones')+a('BastionSystems'),
                clearance=self.report['bore']['cm']>0.)
            assert all(result.values()),result
        return end
