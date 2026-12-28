"""L_Orbit native player inspection of aligned B4 hardware. Existing keys only."""
import qa_starlane
from sector import *
from rv_plan import CABLE
class Case(qa_starlane.Case):
    def enter(self):
        super().enter()
        self.window=None;self.photos={};self.hop=0;self.engage=None;self.newview=False
        self.report.update(images=self.photos)
        u.SystemLibrary.execute_console_command(self.r.world,'DisableAllScreenMessages',self.r.pc)
    def frame(self,n,t):
        r=self.r;p=self.p;k={};v=lambda a:get(p,a)
        if v('Checkpoint')!=7 or (ARG.startswith('Clear')and not v('EvacClear')):
            assert self.window==None
            return super().frame(n,t)
        if self.window is None:self.window=t;self.hopAt=t;self.entry=v('BumpCount')
        def shot(note):
            if note not in self.photos:
                self.photos[note]=[n,xyz(pos),xyz(cam)]
                if GPU:u.SystemLibrary.execute_console_command(r.world,'Shot -nosuffix filename=R4_'+ARG+'_'+note+'.png',r.pc)
        pos=p.get_actor_location();cam=r.cam.get_camera_location();vel=v('Inertia')
        basis=[p.get_actor_forward_vector(),p.get_actor_right_vector(),p.get_actor_up_vector()]
        target=V(CABLE[0],CABLE[1],291.)-cam
        ax,ay,az=[target.dot(m)for m in basis]
        yaw=math.degrees(math.atan2(ay,ax));pitch=math.degrees(math.atan2(az,math.hypot(ax,ay)))
        def aim():
            for key,a in [('MouseX',yaw),('MouseY',pitch)]:
                if abs(a)>.012:k[key]=round(max(-86.,min(86.,a*.468/max(.012,v('LookScale')))),3)
        def fly(dest):
            s=V(*dest)-pos;length=s.length()
            if length<63.:
                k['F']=1.
                return vel.length()<19.
            change=s*(min(478.,length*1.93)/length)-vel
            for axis,(a,b)in zip(basis,[('W','S'),('D','A'),('SpaceBar','LeftControl')]):
                x=change.dot(axis)
                if abs(x)>19.:k[a if x>=0 else b]=1.
            if vel.length()>length*1.99:k['F']=1.
            return False
        age=t-self.window;sub=t-self.hopAt
        pts=[(1460.,-121.,253.),(3598.,-1049.,911.),(5271.,-1976.,1129.),
            (7414.,-2329.,841.),(8403.,-3473.,475.),(9080.,-5556.,89.),(8539.,-6539.,-941.),
            (7437.,-6813.,-1435.),(5331.,-6552.,-1302.),(4118.,-5681.,-914.),(3516.,-4625.,651.),
            (4021.,-2978.,823.),(5791.,-2368.,451.),(6457.,-4931.,307.)]
        names='Portal Sweep Halfway Fore Rake Window Under Nozzles Skirt Below Walkway Fixed Side Hit'.split()
        if age>.23:aim()
        ok=fly(pts[self.hop])
        if self.hop==1 and not self.newview:k['F2']=1.;self.newview=True
        if self.hop==1 and sub>1.7:shot('Corner')
        if self.hop==2 and sub>2.5:shot('Second')
        if self.hop==3 and sub>1.75:shot('Pod')
        if n%12==1:self.path.append([n,self.hop,round(age,2),xyz(pos),v('Life'),v('BumpCount')])
        if (ok and abs(yaw)+abs(pitch)<.55)or(sub>7.5)or (self.hop==13 and v('BumpCount')>self.prior):
            shot(names[self.hop])
            if self.hop==12:self.prior=v('BumpCount')
            self.hop+=1;self.hopAt=t
        self.select(n,k)
        if self.hop>=len(pts)or age>105. or v('Downed')or(self.hop>=4 and not ARG.startswith('Clear')):
            self.summary();self.report.update(circuits=self.hop,contacts=v('BumpCount')-self.entry)
            return True

