"""Run the actual freight route with native controller events. No property writes."""
import qa_road
from qa_road import *
from math import degrees,atan2,hypot,dist
def delta(a):return (a+180.)%360.-180.
def trim(z):return round(float(z),3)
class Case(qa_road.Case):
    def enter(self):
        super().enter()
        self.alt=ACTION=='supplycanal'
        self.path=int(self.alt)
        self.cargo=None;self.contact=None;self.sunrise=None;self.leaving=None
        self.lasttalk=-1;self.taken=0;self.rack=None;self.lastpos=None
        self.out=B/'Checks/Frames'/TAG
        self.testtag=TAG.split('-')[-1]
        if GPU:self.out.mkdir(exist_ok=True,parents=True)
        self.r.doc.update(delivery=[],voices=[],events=[],lifts=0,roadChoice=self.path,footFrames=[],images=[])
    def snap(self,n,tag):
        if GPU:
            name=f'{n:05d}_{tag}'
            path=self.out/(name+'.png')
            self.r.doc['images'].append(name)
            u.SystemLibrary.execute_console_command(self.r.world,'Shot -nosuffix filename="'+path.as_posix()+'"',self.r.pc)
    def frame(self,n,t):
        p=self.p;v=lambda name:get(p,name);q=lambda name:get(self.mover,name)
        d=self.r.doc;qx=xyz1(p.get_actor_location());x,y,z=qx
        vcode=v('VoiceCode')
        if self.lasttalk!=vcode:
            d['voices'].append([n,trim(t),vcode]);self.lasttalk=vcode
        if v('Driving') or v('Checkpoint')!=5:
            if GPU and v('TruckX')>8900. and n%12==0:self.snap(n,'bay')
            if self.cargo is not None:
                self.select(n,{})
                d['events'].append(['unexpectedReboard',n])
                d['assertions']['unexpectedReboard']=False
                return True
            return super().frame(n,t)
        if self.cargo is None:
            self.cargo=n
            d['park']=[v('TruckX'),v('TruckY'),v('TruckHeading'),v('RoadSpeed')]
            d['events'].append(['exit',n,trim(t),qx])
            self.rack=q('FreightPod')
        elapsed=(n-self.cargo)/HZ
        door=[14222.,0.,152.]
        pos=xyz1(v('CargoHandle'));age=v('UnloadingAge');power=v('PowerDocked');open0=v('CargoFreed')
        dist0=dist(pos,qx);dist1=dist(door,qx)
        keys={}
        def steer(t0,tilt):
            e=delta(degrees(atan2(t0[1]-y,t0[0]-x))-v('LookHeading'))
            for k,err in [('MouseX',e),('MouseY',tilt-v('LookAngle'))]:
                if abs(err)>.08:keys[k]=round(max(-95.,min(95.,.428*err/max(.01,v('LookScale')))),4)
            return abs(e)
        grip=v('CargoGrip')
        if not open0:
            if elapsed>.38 and self.contact is None:
                err=steer(pos,-5.)
                if dist0>329. and err<26.: keys['W']=1.
                elif dist0<=329. and v('CanSync') and v('InReach') and v('CargoArmed'):
                    self.contact=n;d['events'].append(['contact',n,trim(t),dist0])
            if self.contact is not None:
                a=(n-self.contact)/HZ
                if ACTION=='unload':
                    if a>.36:keys['E']=1.
                else:
                    if .19<a<.61 or a>1.13:keys['E']=1.
                    if .78<a<.94:
                        self.checks['early_release_resets']=grip<.001 and not open0
                if n-self.contact in (1,12,24,45,54,62):self.snap(n,'grip')
        elif not power:
            if self.sunrise is None:
                self.sunrise=n;d['lifts']+=1;d['events'].append(['release',n,trim(t)])
            if self.alt and 1.17<age<1.36:keys['MouseX']=-8.
            if 1.2<age<1.45:keys['E']=1.
            if 2.2<age<2.33:keys['BackSpace']=1.
            if self.alt and age>2.17:
                err=steer(door,-2.1)
                if dist1>209. and err<28.:keys.update(W=1.,LeftShift=1.)
                if 5.3<age<5.50 and dist1<248.:keys['E']=1.
        else:
            if self.leaving is None:
                self.leaving=n;d['events'].append(['power',n,trim(t),dist1])
            if n-self.leaving>HZ*.42:
                err=steer(door,-2.)
                if dist1>208. and err<18.:keys['W']=1.
                if dist1<242. and v('CanSync') and v('InReach') and n-self.leaving>HZ*1.1:keys['E']=1.
        if GPU and ((open0 and not power and (n-self.sunrise)%5==0)or (power and (n-self.leaving)%15==0)or (not open0 and n%10==0)):
            self.snap(n,'haul')
        row=dict(n=n,t=trim(t),pos=qx,tilt=trim(v('LookAngle')),yaw=trim(v('LookHeading')),release=bool(open0),docked=bool(power),
            age=trim(age),tracking=v('TrackFreight'),grip=trim(grip),range=trim(dist0),door=trim(dist1),active=v('CanSync'),near=v('InReach'),
            queued=bool(v('JumpQueued')),target=xyz1(v('TargetSpot')),handle=pos,control=xyz1(q('FreightControlPoint')),cargo=xyz1(q('FreightPosition')),
            attached=not q('FreightDetached'),received=q('FreightReceived'),pod=xyz1(self.rack.get_actor_location()) if self.rack else None)
        d['delivery'].append(row)
        self.select(n,keys)
        if v('JumpQueued') or elapsed>31.:
            self.select(n,{})
            rows=d['delivery'];carried=[r for r in rows if r['release']]
            d['events'].append(['door',n,trim(t),qx]);d['branchPicked']=v('SavedBranch');d['passage']=v('Passage')
            self.checks.update(body=self.rack is not None,zero_speed=abs(d['park'][3])<18.5,
                no_exit_before_power=not any(r['queued']for r in rows if not r['docked']),
                input=any(.12<r['grip']<.6 for r in rows),
                mounted=max((r['pod'][2]for r in carried if r['pod']),default=0)>742.,
                single=d['lifts']==1,landed=bool(power and row['received'] and row['pod'] and dist(row['pod'],[12865.,-674.,148.2])<3.),
                six_seconds=bool(self.sunrise and self.leaving and 5.87<=(self.leaving-self.sunrise)/HZ<=6.12),
                control_fit=max([dist(r['handle'],r['control']) for r in rows[5:25]] or [999.])<10.,
                exit=bool(v('JumpQueued')and v('Passage')==2 and power and dist1<248.),
                full_delivery=36 in [r[-1]for r in d['voices']] and 35 in [r[-1]for r in d['voices']])
            if self.alt:self.checks['free_camera']=any(not r['tracking'] and 1.36<r['age']<1.6 for r in carried)
            else:self.checks['lift_camera']=any(r['tracking'] and r['tilt']>20. for r in carried)
            return True
