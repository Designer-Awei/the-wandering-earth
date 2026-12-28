"""Exercise Chapter 4 from its actual spawn using key and mouse axis events.
No state writes, teleport, damage injection or time overrides in any case.
"""
import qa_raw
from sector import *
from rv_plan import RESCUE,ENTRY,EXIT,REQUEST
G=u.GameplayStatics
def c(x):return [round(h,2) for h in xyz(x)]
class Case(qa_raw.Case):
    def prepare(self):
        self.enemy=cl(RAIDER)
    def enter(self):
        super().enter()
        self.actors=list(G.get_all_actors_of_class(self.r.world,self.enemy))
        self.stage=-1;self.wave=-1;self.fleet=[];self.path=[];self.maxjoint=0.;self.log=[]
        self.report=self.r.doc;self.first=True;self.was=False;self.aimed=None;self.killcount=-1
        self.reserve=0.;self.minlife=100.;self.lastphase=-1;self.taken=False;self.checked=False
        self.trace=[];self.wasS=0.;self.spacing=0.;self.oldSignals=[]
        self.report.update(phases=self.log,trail=self.path,track=self.trace,contacts=len(self.actors))
        assert len(self.actors)==16
    def summary(self):
        p=self.p;v=lambda k:get(p,k)
        for k in ('Life','Downed','HasOutside','OfflineCount','Rescued','AtReturn','Reentered','Checkpoint','RaidWave','EvacClear','ShieldLoss','Dings','TotalPulses','TotalHits','BarrierHits','FleetScore','BumpCount','HeadingAge','MarkTier','DriftSpeed'):
            self.report[k]=v(k)
        self.report.update(minLife=self.minlife,maxJoint=self.maxjoint)
        self.report['foes']=[{k:get(a,k)for k in ('Squadron','WingSlot','Design','Deployed','Targetable','BlockedCore','Integrity','Dormant','Discharges','Confirmed','Strikes','ClearSight','MarkVisible','Distance')}for a in self.actors]
    def frame(self,n,t):
        p=self.p;v=lambda k:get(p,k);kc={};r=self.r;pos=p.get_actor_location()
        vel=v('Inertia');cam=r.cam.get_camera_location()
        st=v('Checkpoint');rw=v('RaidWave');lost=v('OfflineCount')
        x,y,z=xyz(pos)
        self.minlife=min(self.minlife,v('Life'))
        self.maxjoint=max(self.maxjoint,min(v('InnerClear'),v('OuterClear')))
        if self.stage!=st or self.wave!=rw or self.killcount!=lost:
            if self.stage!=st or self.wave!=rw:self.when=t
            self.stage=st;self.wave=rw;self.killcount=lost
            self.log.append([n,round(t,2),st,rw,lost,c(pos),round(v('Life'),1),v('TotalPulses'),v('Rescued'),v('Reentered')])
            self.summary()
        dt=t-self.when
        basis=[p.get_actor_forward_vector(),p.get_actor_right_vector(),p.get_actor_up_vector()]
        def aim(w,precision=1.):
            target=w-cam;ax,ay,az=[target.dot(m0)for m0 in basis]
            yaw=math.degrees(math.atan2(ay,ax));pitch=math.degrees(math.atan2(az,math.hypot(ax,ay)))
            gain=.473/max(.01,v('LookScale')*(1.-.32*v('Zoom')))
            for key,a in [('MouseX',yaw),('MouseY',pitch)]:
                if abs(a)>.017:kc[key]=round(max(-87.,min(87.,a*gain)),3)
            return max(abs(yaw),abs(pitch))<precision
        def fly(target,cap=394.,stop=32.,turn=True):
            q=V(*target)-pos;size=q.length()
            if turn and size>153.:aim(cam+q)
            if size<stop:kc['F']=1;return True
            desire=q*(min(cap,math.sqrt(max(1.,(size-stop)*414.)),size*1.46)/size)
            delta=desire-vel
            for ax,(ka,kb) in zip(basis,[('W','S'),('D','A'),('SpaceBar','LeftControl')]):
                speed=delta.dot(ax)
                if abs(speed)>11.:kc[ka if speed>0 else kb]=1
            if size<116. and vel.length()>size*1.623:kc['F']=1
            return False
        def tap():
            if n%6==2:kc['E']=1
        baddies=[a for a in self.actors if get(a,'Targetable')and not get(a,'Dormant')]
        live=[a for a in baddies if not get(a,'BlockedCore')]
        signal=0
        if st in (0,1):fly((-1401.,0.,177.),417.,27.)
        elif st==2:
            if v('NearHatch'):kc['F']=1;tap()
            else:fly(ENTRY,249.,33.)
        elif st in (4,8):fly((-370.,0.,177.),316.,41.)
        elif st==6:fly((816.,0.,177.),386.,52.)
        elif st==7:
            if not v('FleetOver'):
                if x<1610.:fly((1975.,0.,177.),425.,36.,True)
                elif ARG=='passive':kc['F']=1
                else:
                    # A midrange holding orbit with gentle pulsed strafing.
                    aimpos=(2654.,-9.+471.*math.sin(t*.474),292.+254.*math.sin(t*.63))
                    fly(aimpos,263.,42.,False)
                    visible=[a for a in live if get(a,'MarkVisible')]
                    choices=visible or live
                    if self.aimed not in choices:self.aimed=None
                    if hasattr(self,'aim_ship') and self.aim_ship(n,t,kc,aim):pass
                    elif choices:
                        if not self.aimed:
                            self.aimed=min(choices,key=lambda a:get(a,'Distance')*(.49 if get(a,'Focusing')else 1.))
                        a=self.aimed;signal=get(a,'WingSlot');at=a.get_actor_location();typ=get(a,'Design');away=max(get(a,'Distance'),100.)
                        tolerance=min(3.1,math.degrees(math.atan2([72.,72.,132.,86.,211.,371.][typ],away))*.89)
                        aligned=aim(at,tolerance)
                        if aligned and not v('Reloading'):kc['LeftMouseButton']=1
                    else:
                        aim(V(9700.,100.,566.))
                        if v('ActiveCharge')<15. and n%9==2:kc['R']=1
            elif not v('EvacClear'):kc['F']=1
            elif not v('Rescued'):
                if v('AtMooring'):kc['F']=1;tap()
                else:fly(RESCUE,541.,49.)
            else:
                # Return to the corridor directly in front of the hatch before
                # pressing E. This uses braking and body-local translation axes.
                if v('NearHatch'):kc['F']=1;tap()
                elif x>3411.:fly((3183.,15.,222.),568.,52.)
                elif x>1127.:fly((1008.,0.,177.),421.,34.)
                else:fly(REQUEST,224.,35.)
        elif st==10:fly((-1778.,0.,177.),297.,34.)
        elif st==11:fly(EXIT,389.,32.)
        self.select(n,kc)
        if n%max(1,HZ//2)==0:
            self.path.append([n,round(t,2),st,rw,c(pos),c(vel),c(cam),c(basis[0]),list(kc),signal,round(v('Life'),1),v('TotalPulses'),v('TotalHits'),v('BumpCount'),v('Stowed'),v('QuietZone')])
            self.trace.append([n,[[get(a,'WingSlot'),get(a,'MarkVisible'),get(a,'ClearSight'),get(a,'Focusing'),c(a.get_actor_location()),round(get(a,'Integrity'),2)]for a in baddies]])
        if v('Downed') or v('AtReturn') or dt>(getattr(self,'wave_limit',49.) if st==7 else 17.)or t>getattr(self,'journey_limit',145.):
            self.select(n,{})
            self.summary()
            ok=v('AtReturn')and v('Rescued')and v('Reentered')and v('EvacClear')and self.maxjoint<.016
            self.report['finished']=ok
            if ARG=='passive':assert v('Downed')and v('Dings')>=5
            else:assert ok,self.path[-1]
            return True

