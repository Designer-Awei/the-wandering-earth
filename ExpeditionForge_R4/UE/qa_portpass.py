"""Validation of the 3-axis route using native player keys and camera input."""
import qa_raw
from sector import *
G=u.GameplayStatics
def c(q):return [round(float(n),1)for n in xyz(q)]
class Case(qa_raw.Case):
    def enter(self):
        super().enter()
        self.guards=[a for a in G.get_all_actors_of_class(self.r.world,u.Actor)if 'PS_Warden_' in a.get_class().get_name()]
        self.st=-1;self.last=0;self.tlog=[];self.slog=[]
        self.tags={};self.cross=0;self.ve=0;self.nohit=0;self.visited=False
        self.r.doc.update(phase=self.slog,trail=self.tlog,actors=len(self.guards))
    def frame(self,n,t):
        hero=self.p;data=self.r.doc
        v=lambda k:get(hero,k)
        st=v('Checkpoint');p=hero.get_actor_location();x,y,z=xyz(p)
        vel=v('Inertia');cam=self.r.cam.get_camera_location()
        if st!=self.st:self.st=st;self.last=t;self.slog.append([n,st,c(p),v('Life')])
        dt=t-self.last
        kc={}
        basis=[hero.get_actor_forward_vector(),hero.get_actor_right_vector(),hero.get_actor_up_vector()]
        def aim(w):
            target=w-cam
            ax,ay,az=[target.dot(m0)for m0 in basis]
            yaw=math.degrees(math.atan2(ay,ax));pitch=math.degrees(math.atan2(az,math.hypot(ax,ay)))
            gain=.49/max(.01,v('LookScale'))
            for key,a in [('MouseX',yaw),('MouseY',pitch)]:
                if abs(a)>.025:kc[key]=round(max(-86.,min(86.,a*gain)),3)
            return max(abs(yaw),abs(pitch))<.96
        def fly(target,cap=288.,stop=23.,align=True):
            q=V(*target)-p
            size=q.length()
            if align and size>144.:aim(cam+q)
            if size<stop:kc['F']=1;return True
            desire=q*(min(cap,math.sqrt(max(1.,(size-stop)*407.)),size*1.44)/size)
            force=desire-vel
            for axis,(ka,kb) in zip(basis,[('W','S'),('D','A'),('SpaceBar','LeftControl')]):
                m0=force.dot(axis)
                if abs(m0)>10.:kc[ka if m0>0 else kb]=1
            if size<118. and vel.length()>size*1.6:kc['F']=1
            return False
        step=v('StatusAge')
        def tap():
            if n%8==1:kc['E']=1
        d=[a for a in self.guards if not get(a,'Dormant')]
        if st==0:fly((-2470.,0.,175.),242.)
        elif st==1 and d:
            a=d[0]
            if x<-2480.:fly((-2391.,-18.,177.),198.,33.,False)
            else:kc['F']=1
            if aim(a.get_actor_location()) and x>-2640.:kc['LeftMouseButton']=1
        elif st==2:
            if v('AtHelm'):kc['F']=1;tap()
            else:fly((-1217.,266.,173.),263.)
        elif st==3:
            if ACTION=='stay':
                if v('AtReturn'):kc['F']=1;self.visited=True
                elif x>-2244.:fly((-2384.,0.,177.),291.)
                else:fly((-3383.,0.,176.),236.)
            elif v('NearHatch')and step>.51:kc['F']=1;tap()
            else:fly((-1234.,-6.,167.),186.)
        elif st in [4,8,10,6]:
            if st==4:fly((-379.,0.,177.),204.)
            if st==6:fly((510.,0.,178.),224.)
            if st==8:fly((-433.,0.,177.),214.)
            if st==10:fly((-1538.,0.,172.),209.)
        elif st==7:
            if not v('OverWheel'):fly((892.,-72.,157.),233.)
            elif not v('NearHatch'):fly((233.,0.,177.),234.)
            else:kc['F']=1;tap()
        elif st==11:
            if v('AtReturn'):self.visited=True;kc['F']=1
            else:fly((-3413.,0.,176.),273.)
        self.select(n,kc)
        self.cross=max(self.cross,min(v('OuterClear'),v('InnerClear')))
        self.ve=max(self.ve,v('DriftSpeed'))
        if n%max(1,HZ//2)==0:
            self.tlog.append([round(t,2),st,c(p),c(vel),c(cam),list(kc),round(v('Life')),v('TotalHits'),v('TotalPulses'),v('BumpCount'),round(v('InnerClear'),1),round(v('OuterClear'),1),[c(a.get_actor_location())for a in d]])
        if v('Downed')or self.visited or dt>17. or t>90.:
            self.select(n,{})
            data.update(exit=self.visited,maxBoth=self.cross,maxSpeed=self.ve,**{k:v(k)for k in 'Rescued OverWheel Reentered StarLook HasOutside OfflineCount TotalHits TotalPulses Life BumpCount Checkpoint Downed'.split()})
            return True