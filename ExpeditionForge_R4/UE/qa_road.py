"""Controller-only heavy haul verification. Steering is digital key input, no transform writes."""
import qa_raw
from sector import *
sys.path.append(str(B));import roads as rd
G=u.GameplayStatics
def xyz1(p):return [round(float(x),2)for x in xyz(p)]
def active(actors,name):return next(a for a in actors if a.get_actor_label()==name)
class Case(qa_raw.Case):
    def enter(self):
        super().enter();w=self.r.world
        actors=G.get_all_actors_of_class(w,u.Actor)
        self.bone=active(actors,'Backbone')
        self.yoke=active(actors,'Yoke')
        self.wheel=active(actors,'Roll_01_L')
        self.mover=next(a for a in actors if a.get_class().get_name()=='BP_PS_Convoy_C')
        self.hands=get(self.mover,'Driver')
        self.shutter=next(a for a in actors if a.get_actor_label()=='PS07_Closed_FrostSeal')
        self.path=1 if ACTION in ('trench','rough') else 0
        self.old=-1;self.bay=False;self.n=0;self.returns=0;self.warped=False;self.fork=0
        self.r.doc.update(states=[],trail=[],plate=[],hit=[],weather=[],foot=[],branch=self.path)
    def frame(self,n,t):
        hero=self.p;doc=self.r.doc
        v=lambda k:get(hero,k)
        s=v('Checkpoint');x,y,z=[v('Truck'+k) for k in 'XYZ']
        h=v('TruckHeading');speed=v('RoadSpeed');wt=v('TurnInput')
        cam0=self.r.cam.get_camera_location();p=hero.get_actor_location()
        pos=self.bone.get_actor_location()
        r=self.bone.get_actor_rotation()
        ks={}
        def key(s):ks[s]=1.
        if s!=self.old:
            self.old=s;self.at=t
            doc['states'].append([n,s,x,y,h,xyz1(p)])
        if v('InCut'):
            if t>.44 and n%10<2:key('Enter')
        elif v('Driving'):
            bay=bool(self.path==1 and not self.bay)
            ax=-41600. if bay else 10875.
            switch=bool(x>430. and not v('CrabMode'))
            if switch and n%9==0:key('Q')
            if v('BumpAge')<.034:doc['hit'].append([n,x,y,h,v('ClearLeft'),v('ClearRight')])
            if ACTION=='rough' and x<5240. and not self.warped:
                if doc['hit']:
                    key('Backspace');self.warped=True;self.bay=True
                else:key('W')
            else:
                if 93<=n<176 and n%17==0:key('V')
                if 258<=n<259:key('R')
                dx=ax-x
                if dx<335. and (v('AtBay') if bay else v('CanPark')) and v('CanSync')and abs(speed)<17.:
                    if n%6<=1:key('E')
                elif dx<61.:
                    if speed>29.:key('SpaceBar')
                    elif dx<-169.:key('S')
                    elif not v('CanSync') and speed<8.:key('SpaceBar')
                else:
                    pre=940. if x<-6000. else 611. if x<4600. else 532.
                    if dx<2820.:pre=min(pre,690.)
                    kph=min(pre,math.sqrt(max(1.,2*393.*(dx-65.))))
                    if speed<kph-4.:key('W')
                    elif speed>kph+23. or abs(speed)>0. and dx<speed*speed/821.+68.:key('SpaceBar')
                if x<180.:
                    look=max(785.,abs(speed)*1.396)
                    targ=rd.line(rd.B if self.path else rd.A,x+look)
                    target=math.degrees(math.atan2(targ-y,look))
                    err=target-h-2.58*wt
                else:
                    look=max(331.,abs(speed)*.7)
                    target=rd.gate(x+look*.694)
                    err=(target-y-h*5.35-wt*48.)*.133
                if abs(err)>.64:key('D' if err>0 else 'A')
        elif s==6:
            self.bay=True
            if t-self.at<.74:key('W')
            elif t-self.at<1.36:key('S')
            elif v('NearTruck') and n%6<=1:key('E')
        elif s==5:
            if not v('InReach'):key('W')
        self.select(n,ks)
        if n%12==1:
            doc['trail'].append([round(t,2),s,round(x),round(y),round(z,1),round(h,2),round(speed),v('SavedBranch'),v('CrabMode'),round(v('ClearLeft')),round(v('ClearRight')),v('VehicleView'),round(v('DoorRatio'),2),round(v('BumpAge'),1),xyz1(p),xyz1(cam0)])
            doc['plate'].append([n,xyz1(pos),round(r.yaw,3),round(r.pitch,3),round(self.yoke.root_component.get_relative_rotation().roll,3) if hasattr(self.yoke.root_component,'get_relative_rotation')else round(get(self.yoke.root_component,'relative_rotation').roll,2),round(self.hands.get_position(),4),round(wt,3),round(self.shutter.get_actor_location().z,1)])
            if not v('Driving'):doc['foot'].append([n,xyz1(p),s,v('CanSync'),v('NearTruck'),v('InReach')])
        if t>157. or (s==5 and v('InReach')) or s==5 and t-self.at>24. or s==6 and t-self.at>12.:
            self.select(n,{})
            doc.update(exit=s==5 and v('InReach'),branchPicked=v('SavedBranch'),parked=[x,y,h],passage=v('Passage'),p=xyz1(p),end=s,seal=v('DoorRatio'),walked=self.bay)
            return True

