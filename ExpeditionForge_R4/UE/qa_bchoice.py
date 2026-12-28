"""Test consuming the entire magazine on optional contacts in one wave.
Everything is a native key or mouse input. No camera, actor, gun or mission writes.
"""
from qa_bastion import *
from qa_bedge import sight
import qa_starlane,qa_bastion
class Case(qa_bastion.Case):
    wave_limit=138.
    journey_limit=246.
    def prepare(self):
        super().prepare()
        self.auxiliary=cl(plan.OUTRIDER)
    def enter(self):
        super().enter()
        self.capitals=sorted([a for a in G.get_all_actors_of_class(self.r.world,self.auxiliary)if get(a,'Capital')and not get(a,'Relief')],key=lambda a:a.get_actor_location().x)
        self.infantry=sorted([a for a in self.troops if not get(a,'Allied')],key=lambda a:(get(a,'TacticalId')+3)%8)
        self.order=[3,6,6,6,6]if 'Mixed'in ARG else [6,6,6,6,3]
        self.exited=False;self.depleted=False;self.look=None;self.contact=None
        self.target_age=0;self.failed=0;self.last_attempt=-1.;self.dry_time=None
        self.orders=self.report['choices']=[]
        self.press_history=self.report['verifying']=[]
        self.scored=self.report['optional_impacts']=[]
        self.report.update(auxiliary=len(self.capitals),hostiles=len(self.infantry))
        assert len(self.capitals)==4 and len(self.infantry)==8
    def point(self,a,kind):
        return get(a,'PanelTorso').get_world_location() if kind==3 else a.get_actor_location()
    def train(self,keys,n,t,kind):
        v=lambda k:get(self.p,k);r=lambda k:get(self.node,k);g=lambda k:get(self.cannon,k)
        available=self.infantry if kind==3 else self.capitals
        pool=[]
        for a in available:
            if not get(a,'Attackable') or get(a,'Dormant'):continue
            y,p=sight(self.point(a,kind))
            if abs(p)<22.93 and abs(y)<52.8:pool.append(a)
        if not pool:return
        if self.look not in pool or t-self.target_age>1.69:
            self.look=pool[(pool.index(self.look)+1)%len(pool)]if self.look in pool else pool[0]
            self.target_age=t;self.contact=None
        point=self.point(self.look,kind)
        lead=point if self.contact is None else point+(point-self.contact)*(1./.41-.5)
        self.contact=point
        yaw,pitch=sight(lead)
        gain=.41/(v('LookScale')*(.767-.459*v('BastionScope')))
        for key,delta in (('MouseX',yaw-v('BastionHeading')),('MouseY',pitch-v('BastionTilt'))):
            if abs(delta)>.001:keys[key]=round(max(-36.,min(36.,delta*gain)),5)
        if n%5==0:self.press_history.append([n,kind,r('BastionClass'),self.look.get_name(),c(point),round(yaw,2),round(pitch,2)])
        if r('BastionClass')==kind and g('Candidate')==self.look and r('BastionRunning') and t-self.last_attempt>.22:
            keys['LeftMouseButton']=1;self.last_attempt=t
            self.orders.append(dict(frame=n,target=self.look.get_name(),kind=kind,position=c(point),wave=v('RaidWave')))
    def frame(self,n,t):
        self.record(n,t)
        v=lambda k:get(self.p,k);r=lambda k:get(self.node,k);g=lambda k:get(self.cannon,k)
        if v('Checkpoint')==7 and not self.exited:
            assert t<67. and not v('Downed'),(self.orders,self.press_history[-6:])
            keys={};s=g('Spent');z=g('Strikes')
            if z>len(self.scored):
                target=g('Tracked')
                assert self.orders[-1]['target']==target.get_name() and get(target,'Dormant')
                self.scored.append(dict(frame=n,k=g('ShotClass'),wave=v('RaidWave'),target=target.get_name(),
                       total=g('Points'),aux=g('AuxHits'),suits=g('SquadHits'),flags=g('FlagHits'),main=v('FleetScore')))
                self.look=self.contact=None
            if not v('OnBastion'):
                if self.depleted:self.exited=True
                else:self.operate(n,t,keys)
            elif s==plan.LIMIT and z==plan.LIMIT:
                if r('BastionElapsed')>2.95 and self.dry_time is None:
                    self.dry_time=t;keys['LeftMouseButton']=1
                elif self.dry_time is not None and t-self.dry_time>.66 and not v('BastionLeaving'):
                    self.depleted=True;keys['E']=1
            elif s<plan.LIMIT and not g('Winding') and not g('InTransit') and v('BastionAge')>.91:
                self.train(keys,n,t,self.order[s])
            if not self.exited:
                self.select(n,keys);return
        end=qa_starlane.Case.frame(self,n,t)
        if end:
            checks=self.report['assertions']
            checks.update(free_targets=[a['k']for a in self.scored]==self.order,
                first_wave=all(a['wave']==1 for a in self.scored),
                distinct=len(set(a['target']for a in self.scored))==plan.LIMIT,
                optional_ship=g('AuxHits')==self.order.count(6),
                optional_unit=g('SquadHits')>=self.order.count(3),
                limited=g('Remaining')==0 and g('Spent')==g('Strikes')==len(self.shots)==plan.LIMIT and g('Refusals')>=1,
                no_extra_credit=v('BastionCredited')==g('MachineHits') and g('CoreHits')==g('NodeHits')==0,
                credit=g('Points')==sum(g(k)for k in ('MachineHits','AuxHits','FlagHits','SquadHits')),
                backup=v('FleetOver') and v('TotalHits')>0 and 13<=v('FleetScore')==v('OfflineCount')<=16,
                returned=v('Rescued')and v('Reentered')and v('AtReturn')and self.exited)
            assert all(checks.values()),(checks,self.scored)
        return end
