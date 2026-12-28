"""R4 live-input patrol / shield / map and return check. Use normal mouse aim."""
from qa_starlane import *
from rv_stage import FLIGHT
import qa_starlane
class Case(qa_starlane.Case):
    def prepare(self):
        super().prepare()
        self.ships=cl(FLIGHT)
    def enter(self):
        super().enter();self.group=list(G.get_all_actors_of_class(self.r.world,self.ships))
        self.aux=[];self.slot=None;self.marks=set();self.launch=[]
        self.report.update(support=len(self.group),damage_flight=self.aux,milestones=self.launch)
        assert len(self.group)==35
    def snap(self,kind,n):
        if kind in self.marks:return
        self.marks.add(kind)
        self.launch.append([kind,n,round(n/HZ,3)])
        if GPU:
            u.SystemLibrary.execute_console_command(self.r.world,'Shot -nosuffix filename=R4_'+ARG+'_'+kind+'.png',self.r.pc)
    def select(self,n,kc):
        p=self.p;v=lambda k:get(p,k)
        rw=v('RaidWave');stage=v('Checkpoint');time0=v('RaidAge')
        if stage==1 and .24<v('StatusAge')<.777 or stage==7 and rw==1 and .18<time0<.64:
            kc['Tab']=1
            if stage==1 and v('StatusAge')>.41:self.snap('Navigation',n)
            if rw and time0>.29:self.snap('DogfightMap',n)
        dt=self.r.doc.get('seconds',0.)-self.when
        mode=None
        if rw==2 and .29<time0<6.15 and not v('ReliefScore'):
            mode='aux'
        elif rw==3 and v('ShieldLoss')<3 and v('BarrierHits')<4 and 5.05<time0<10.61:
            mode='probe'
        if rw==4 and v('EvacClear') and v('Rescued') and v('ExitRange')>4214.:
            if .35<v('HandoffAge')<1.75:kc['K']=1;kc['F']=1
        if mode:
            cam=self.r.cam.get_camera_location()
            basis=[p.get_actor_forward_vector(),p.get_actor_right_vector(),p.get_actor_up_vector()]
            if mode=='probe':
                target=next((a for a in self.actors if get(a,'Design')==5 and get(a,'Targetable')),None)
            else:
                if not self.slot:
                    grp=[a for a in self.group if (get(a,'Attackable') and not get(a,'Relief') and not get(a,'Capital'))]
                    if grp:
                        self.slot=min(grp,key=lambda a:get(a,'WorldLocation').length()+abs(get(a,'WorldLocation').z)*.71)
                target=self.slot
            if target:
                aim=target.get_actor_location()-cam
                if 'LeftMouseButton'in kc:del kc['LeftMouseButton']
                x,y,z=[aim.dot(k)for k in basis];yaw=math.degrees(math.atan2(y,x));pitch=math.degrees(math.atan2(z,math.hypot(x,y)))
                f=.64/max(.01,v('LookScale')*(1.-.32*v('Zoom')))
                for key,deg in [('MouseX',yaw),('MouseY',pitch)]:kc[key]=max(-85.,min(85.,f*deg))
                if max(abs(yaw),abs(pitch))<(.57 if mode=='aux'else 1.26):
                    if not v('Reloading'):kc['LeftMouseButton']=1
                if n%3==0:self.aux.append([n,mode,v('TotalPulses'),v('BarrierHits'),v('ReliefScore'),v('OfflineCount'),get(target,'Integrity')])
        if v('ReliefScore')>0:self.snap('Outrider',n)
        if v('BarrierHits')>=1:self.snap('Protected',n)
        if v('AtReturn'):
            self.checks.update(nonessential=v('ReliefScore')>0,shielded=v('BarrierHits')>0,
                secured=v('ShieldLoss')==3,valid=v('Rescued') and v('Reentered')and not v('Downed'))
        return super().select(n,kc)
    def frame(self,n,t):
        final=super().frame(n,t)
        if final:
            assert set(self.checks)=={'nonessential','shielded','secured','valid'} and all(self.checks.values()),self.checks
        return final

