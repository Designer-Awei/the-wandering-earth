"""Finish normal missions with native controller input and preserve a repeatable take for the capture-only copy."""
from core import *
from sector import FOE,LINK
from sites import *
from qa_raw import Case as Input
class Case(Input):
    def prepare(self):self.foe=cl(FOE);self.link=cl(LINK)
    def enter(self):
        super().enter()
        self.space=MAP.endswith('Drift')
        self.foes=sorted(u.GameplayStatics.get_all_actors_of_class(self.r.world,self.foe),key=lambda o:get(o,'Offset'))
        self.sites=sorted(u.GameplayStatics.get_all_actors_of_class(self.r.world,self.link),key=lambda o:get(o,'SequenceID'))
        self.maxlife=100.;self.minlife=100.;self.trace=[];self.steps=[];self.history=[]
        self.r.doc.update(stage=self.steps,route=self.trace,map=MAP,raw=True)
        self.phase=-1;self.begin=0;self.breaks=[];self.done=None
    def frame(self,n,t):
        a=self.p;v=lambda k:get(a,k);s=v('Checkpoint')
        ground=not self.space
        tools={};point=a.get_actor_location();vel=v('Inertia')
        want=v('TargetSpot');delta=want-point;dist=math.dist(xyz(point),xyz(want))
        self.minlife=min(self.minlife,v('Life'))
        if self.phase!=s:
            self.steps.append([s,n,round(t,2)]);self.phase=s;self.begin=n
        def info(k,c,val):self.checks[k]=[bool(c),val]
        def energy():return [round(v(z),4)for z in ('Life','OpTime','PlanarSpeed','Interact','RailPosition')]
        def pose():
            return [round(o,3)for o in xyz(point)+xyz(vel)]+energy()+[round(get(x,'Clock'),3) for x in self.foes]
        if n%int(HZ*.5)==0 or self.begin==n:self.trace.append([n,round(t,3),s,[round(i,2) for i in xyz(point)],round(dist,2),round(v('DriftSpeed'),2),energy()])
        def button(k):tools[k]=1
        # Fifteen undisturbed frames allow a fresh first-person hand pose. A help stop is deliberately inserted under fire.
        if n==22:button('E')
        if n in [73,116]:button('F1')
        if n==80:
            info('manual_appears',v('InBriefing')and v('HintsHidden'),v('OpTime'))
            self.hold=pose()
        if n==112:
            errors=math.dist(self.hold,pose())
            info('paused_clock_ai_body',errors<.01,errors)
        if n==121:info('resume',not v('InBriefing')and not v('HintsHidden'),v('OpTime'))
        if n==52:button('V')
        if n==143:button('V')
        if n==63:info('third_person',v('ThirdPerson'),v('ThirdPerson'))
        if n==154:info('first_person',not v('ThirdPerson'),v('ThirdPerson'))
        if self.space:
            if n>=23 and not v('Delivered'):
                if dist<257:
                    button('F');button('E')
                elif dist<365 and v('DriftSpeed')>189:button('F')
                else:
                    maxRate=min(448.,.91*dist)
                    inp=[s0*maxRate/max(dist,1.)-v0 for s0,v0 in zip(xyz(delta),xyz(vel))]
                    for e,(plus,minus)in zip(inp,[('W','S'),('D','A'),('SpaceBar','LeftControl')]):
                        if e>14.:button(plus)
                        elif e<-14.:button(minus)
        else:
            if s in (2,4):button('E')
            if n>=23 and 0<s<5:
                dx=v('RailPosition')-point.x
                if dx>236.:button('W')
                elif dx<147.:button('S')
        if v('Delivered')or v('Downed')or t>61.:
            if self.done is None:self.done=n
            tools={}
            if n-self.done>25:
                info('complete',v('Delivered')and not v('Downed'),v('Life'))
                info('continuous',list(range(4 if self.space else 6))==[a[0]for a in self.steps],self.steps)
                info('unmodified',not v('UseFrameInput'),v('UseFrameInput'))
                info('nonviolent_route',v('TotalPulses')==0,v('TotalPulses'))
                if self.space:info('signal_lamps',len(self.sites)==3 and all([get(a,'Linked')for a in self.sites]),[get(a,'Linked')for a in self.sites])
                errors=[k for k,z in self.checks.items()if not z[0]]
                self.r.doc.update(errors=errors,min_life=self.minlife,hits=v('Dings'),clock=v('OpTime'),result='complete'if v('Delivered')else 'loss'if v('Downed')else 'timeout')
                assert not errors,errors
                return True
        self.select(n,tools)

