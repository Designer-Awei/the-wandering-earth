"""End-to-end five-round gunnery. Uses only real keys and mouse, reads actual transforms."""
import qa_soundcheck,qa_bastion
from qa_bastion import *
from qa_bedge import sight
class Case(qa_soundcheck.Case):
    full_volley=True
    def prepare(self):
        super().prepare()
        self.mast_type=cl('/Game/Polar/Logic/BP_PS_Mast')
    def enter(self):
        super().enter()
        self.slower=self.slowpan=True
        self.cinema=ARG.startswith('Cinema')
        self.capitals=[a for a in self.fleet if get(a,'Capital') and not get(a,'Relief')]
        assert len(self.capitals)==4
        self.choice=None;self.aim_time=0.;self.wound=-1
        self.unseen=self.report['traverse']=[]
        self.report['rail_events']=[]
        self.report['peaks']={}
        self.lastpulse=None
        self.far,=G.get_all_actors_of_class(self.r.world,self.mast_type)
        self.carrier=get(self.far,'Aurora')
        self.convoy=self.report['relief_arc']=[]
        assert self.carrier.static_mesh.get_name()=='SM_PS_RVDaybreak'
        for k in ('Aurora','Sentry','Tender','Picket'):
            assert get(self.far,k).get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    def record(self,n,t):
        super().record(n,t)
        g=lambda k:get(self.cannon,k)
        band=(g('Spent'),g('Winding'),g('InTransit'),g('Strikes'),g('TrackClass'))
        if band!=self.lastpulse:
            self.lastpulse=band
            self.report['rail_events'].append([n,round(t,4),*band,g('Remaining')])
        if get(self.p,'OnBastion'):
            for k in ('Magnetic','Igniter','JetLight','Firelight'):
                value=round(get(get(self.cannon,k),'intensity'),2)
                self.report['peaks'][k]=max(self.report['peaks'].get(k,0.),value)
        if n%max(1,HZ//4)==0 and get(self.p,'Checkpoint')>=6:
            active=any(not get(get(self.far,k),'hidden_in_game') for k in ('BlastPort','BlastStarboard','LancePortA','LancePortB','LanceStarboardA','LanceStarboardB'))
            self.convoy.append([n,round(t,3),get(self.node,'Severed'),get(self.far,'DistantReports'),active,
                c(self.carrier.get_world_location()),c(get(self.far,'Sentry').get_world_location())])
    def operate(self,n,t,keys):
        a=lambda k:get(self.node,k);v=lambda k:get(self.p,k)
        wave=v('RaidWave');age=v('RaidAge');s=a('BastionSpent');since=a('BastionElapsed')
        if wave<3 or not v('OnBastion'):
            return super().operate(n,t,keys)
        if v('FleetOver'):
            self.leave=True
            if v('OnBastion') and not v('BastionLeaving') and since>3.4:keys['E']=1
            return True
        if s==5:return True
        if self.cinema and s==2 and age<3.13:return True
        if self.cinema and s==2 and age>5.73:keys['RightMouseButton']=1
        if self.cinema and s==3 and since<1.26:keys['RightMouseButton']=1
        if s==4 and since<.86:keys['RightMouseButton']=1
        if s==3 and since>3.124:keys['RightMouseButton']=1
        if a('BastionCharging') or a('BastionAirborne') or since<2.27:return True
        if s==2:
            pool=[a0 for a0 in self.capitals if get(a0,'Attackable') and not get(a0,'Dormant')
                  and all(abs(q)<limit for q,limit in zip(sight(a0.get_actor_location()),(51.,21.)))]
            if not pool:return True
            if self.choice not in pool or t-self.aim_time>(5.11 if self.cinema else 2.9):
                pool.sort(key=lambda a0:abs(sight(a0.get_actor_location())[0]-14.))
                self.choice=pool[(pool.index(self.choice)+1)%len(pool)] if self.choice in pool else pool[0]
                self.aim_time=t
            kind=6;who=self.choice;opening=6.437 if self.cinema else 2.147
        else:
            slot=6 if s==3 else 7
            targets=[obj for obj in self.actors if get(obj,'Squadron')==3 and get(obj,'WingSlot')==slot and get(obj,'Targetable')]
            if not targets:return True
            kind=4 if s==3 else 5;who=targets[0];opening=8.135 if s==3 else 14.243
            if self.cinema:opening=12.235 if s==3 else 19.316
        target=who.get_actor_location()
        y,p=sight(target)
        gain=.43/(v('LookScale')*(.767-.459*v('BastionScope')))
        speed=26.5/HZ
        delta=(y-v('BastionHeading'),p-v('BastionTilt'))
        for axis,d in zip(('MouseX','MouseY'),delta):
            if abs(d)>.013:keys[axis]=round(max(-speed,min(speed,d))*gain,5)
        if n%7==0:self.unseen.append([n,kind,who.get_name(),c(target),round(y,2),round(p,2),a('BastionClass'),round(since,3)])
        if max(map(abs,delta))<1.43 and a('BastionClass')==kind and a('BastionRunning') and age>opening and t-self.last_attempt>.41:
            if (kind==6 and get(self.cannon,'Candidate')!=who) or (kind==5 and v('ShieldLoss')<3):return True
            keys['LeftMouseButton']=1;self.last_attempt=t
        return True
    def frame(self,n,t):
        done=super().frame(n,t)
        if done:
            wind=[e for e in self.report['rail_events'] if e[3]]
            assert len(wind)==5,wind
            spans=[round((shot['fired']-step[0])/HZ,5) for shot,step in zip(self.shots,wind)]
            self.report['induction_seconds']=spans
            far=[q for q in self.convoy if not q[2]]
            quiet=[q for q in self.convoy if q[2]][2:]
            checks=self.report['assertions']
            checks.update(complete_charges=all(plan.CHARGE-.0001<=dt<=plan.CHARGE+1.001/HZ for dt in spans),
                    high_screen=far[-1][3]>=10 and sum(int(q[4])for q in far)>19 and math.dist(far[0][5],far[-1][5])>14000.,
                    ceasefire=len(quiet)>32 and all(not q[4]and q[3]==quiet[0][3]for q in quiet),
                    runout=math.dist(quiet[-1][5],far[-1][5])>57000. and math.dist(quiet[-1][6],far[-1][6])>123000.,
                    heavy_contacts=[s['type'] for s in self.shots]==[1,1,6,4,5],
                    physical_count=sorted(self.report['witness'])==list(range(6)),
                    three_nodes_and_core=self.report['CoreHits']==1 and self.report['NodeHits']==3,
                    flash_lights=all(q>120. for q in self.report['peaks'].values()),
                    five_powered_impacts=all(s['out']>=1 for s in self.shots))
            assert all(checks.values()),checks
        return done
