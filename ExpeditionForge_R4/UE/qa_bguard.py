"""Adversarial interaction checks using exclusively keyboard and mouse input."""
import qa_bastion
from qa_bastion import *
class Case(qa_bastion.Case):
    def enter(self):
        super().enter()
        self.mode='ladder';self.leader=0.;self.pauselevel=None;self.triggered=0;self.release=0
        self.steps=[];self.report['guard']=self.steps;self.third=False
    def frame(self,n,t):
        v=lambda k:get(self.p,k);a=lambda k:get(self.node,k);g=lambda k:get(self.cannon,k)
        if v('Checkpoint')<7:
            return super().frame(n,t)
        self.record(n,t)
        kc={};elapsed=t-self.leader;on=v('OnBastion');age=v('BastionAge')
        ch=a('BastionCharging');spent=a('BastionSpent');w=v('RaidWave')
        dry=a('BastionDry');num=a('BastionCount')
        def step(key):
            self.steps.append((n,t,key,w,ch,spent,num,dry,age,v('BastionVisits'),v('ThirdPerson'),c(self.p.get_actor_location())))
            self.mode=key;self.leader=t
        def check(key,condition):
            self.checks[key]=bool(condition);assert condition,(key,self.steps[-6:],self.timeline[-4:])
        def board():
            if v('BastionNear'):kc['E']=1
            else:
                p=self.p.get_actor_location()
                self.fly(kc,(721.,65.,418.) if p.x<480. and p.z<310. else (833.,496.,783.))
        def lock():
            if a('VanguardOpen'):self.aim(kc,a('VanguardHotspot'))
            return a('BastionClass')==1 and age>1.18 and a('BastionRunning')
        if self.mode=='ladder':
            if not self.third:kc['V']=1;self.third=True
            if not on:board()
            if v('BastionNear') or on:kc['LeftMouseButton']=1
            if age>1.64:step('safe')
        elif self.mode=='safe':
            check('held_before_arming',not ch and num==plan.LIMIT and v('ThirdPerson') and not v('Downed'))
            self.aim(kc,V(8221.,10823.,6197.))
            if a('BastionClass')==0 and elapsed>.52:
                kc['LeftMouseButton']=1;step('empty')
        elif self.mode=='empty':
            if elapsed>.28:
                check('dry_no_target',dry>0 and not ch and spent==0)
                step('wind')
        elif self.mode=='wind':
            if lock():kc['LeftMouseButton']=1
            if ch and a('BastionCharge')>.17:
                step('hold');kc['F1']=1
        elif self.mode=='hold':
            if v('InBriefing'):
                if self.pauselevel is None:self.pauselevel=a('BastionCharge')
                if elapsed>.72:
                    check('pause_during_charge',abs(a('BastionCharge')-self.pauselevel)<.0001 and spent==0)
                    kc['F1']=1;step('resume')
        elif self.mode=='resume':
            if not v('InBriefing'):
                kc['E']=1;step('cancel')
        elif self.mode=='cancel':
            if not on and elapsed>.65:
                check('cancel_no_spend',num==plan.LIMIT and not ch and not v('ObserverCamera') and v('ThirdPerson'))
                step('retry')
        elif self.mode=='retry':
            if not on:board()
            elif lock():
                kc['LeftMouseButton']=1;step('track')
        elif self.mode=='track':
            if a('BastionAirborne'):
                check('spend_once',num==plan.LIMIT-1 and spent==1)
                kc['BackSpace']=1;step('bail')
        elif self.mode=='bail':
            if elapsed>.634:
                check('bailout_resolves',not on and not v('ObserverCamera') and a('BastionStrikes')==1 and a('VanguardSunk')==1)
                check('no_free_round',num==plan.LIMIT-1 and spent==1)
                step('return')
        elif self.mode=='return':
            if not on:board()
            elif age>1.41:
                check('repeat_ladder',v('BastionVisits')==3 and num==plan.LIMIT-1 and on and v('ThirdPerson'))
                kc['E']=1;step('release')
        elif self.mode=='release':
            if not on and elapsed>.96:
                check('restored_suit',not v('ObserverCamera') and v('ThirdPerson') and not v('FlightHold')and self.p.get_actor_enable_collision())
                check('no_suit_ammo_lost',v('TotalPulses')==0)
                self.report['finished']=True
                self.select(n,{})
                return True
        self.select(n,kc)
        assert not v('Downed') and t<79. and (self.mode=='ladder' or t-self.leader<15.),(self.steps,self.timeline[-3:])
