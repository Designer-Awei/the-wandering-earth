"""Native key and mouse test. The only console writes are input, disabling screen
messages and making screenshots. No player/actor state writes, level skips or damage injection."""
from qa_starlane import *
import qa_starlane
import bastion_plan as plan
class Case(qa_starlane.Case):
    full_volley=False
    wave_limit=74.
    journey_limit=175.
    def prepare(self):
        super().prepare()
        self.battery=cl(plan.BS);self.troop=cl(plan.SQUAD);self.frigate=cl(plan.FRIGATE)
    def enter(self):
        super().enter()
        self.node=get(self.p,'RouteNode')
        self.cannon,=list(G.get_all_actors_of_class(self.r.world,self.battery))
        self.ships=list(G.get_all_actors_of_class(self.r.world,self.frigate))
        self.troops=list(G.get_all_actors_of_class(self.r.world,self.troop))
        assert len(self.ships)==2 and len(self.troops)==16
        self.grip=get(self.cannon,'Handles')
        self.mitts=get(self.cannon,'Gloves')
        self.report['handles']=dict(linked=self.mitts.get_attach_parent()==self.grip,max_mm=0.,error_mm=0.,presses=[])
        assert self.report['handles']['linked']
        self.logb=[];self.timeline=[];self.images={}
        self.shots=[];self.firstmark=-1;self.previous=None;self.tick0=-1;self.clear=0;self.idle=0
        self.killed=0;self.leave=False;self.first_time=None;self.mode='acquire';self.last_attempt=0.
        self.slowpan='broadside' in ARG.lower()
        self.slower=self.slowpan or 'duel' in ARG.lower()
        self.core=ARG.lower().startswith('core');self.first_hold=0.;self.peak_lock=0.;self.imageorder=[]
        self.report.update(ships=len(self.ships),suits=len(self.troops),gun_events=self.logb,activations=self.shots,diagnostic=self.timeline,images=self.images)
        if GPU:self.exec0('DisableAllScreenMessages')
    def exec0(self,line):u.SystemLibrary.execute_console_command(self.r.world,line,self.r.pc)
    def record(self,n,t):
        p=self.p;v=lambda k:get(p,k);a=lambda k:get(self.node,k);g=lambda k:get(self.cannon,k)
        w=v('RaidWave');on=v('OnBastion');age=v('BastionAge');r=a('BastionCount')
        self.minlife=min(self.minlife,v('Life'))
        self.report.update({k:g(k) for k in ('FlagHits','AuxHits','MachineHits','CoreHits','NodeHits','SquadHits')})
        key=(w,on,v('BastionNear'),v('BastionLeaving'),a('BastionCharging'),a('BastionAirborne'),r,a('BastionStrikes'),a('BastionScore'),v('OfflineCount'),v('ShieldLoss'),a('BastionDry'))
        self.report.update({k:a(k)for k in 'BastionSpent BastionCount BastionStrikes BastionScore BastionTotal BastionDrones BastionTroops BastionSystems BastionDry BastionFrigates VanguardSunk VanguardSalvos EvaRedDown EvaBlueDown EvaPilotKills EvaSalvos EvaCrossHits EvaPilotHits'.split()})
        self.report.update({k:v(k)for k in ('BastionCredited','FleetScore','BastionVisits','Downed','Life','OfflineCount','AtReturn','Rescued','Reentered')})
        if v('Checkpoint')==7 and self.first_time==None:self.first_time=t
        if on:
            grip=self.report['handles']
            motion=round(-get(self.grip,'relative_location').x*10.,3)
            grip['max_mm']=max(grip['max_mm'],motion)
            grip['error_mm']=max(grip['error_mm'],round((self.grip.get_world_location()-self.mitts.get_world_location()).length()*10.,4))
            if motion>13.5 and g('Spent') not in grip['presses']:grip['presses'].append(g('Spent'))
        note=n%max(1,HZ//5)==0
        if key!=self.previous:
            self.previous=key
            self.logb.append([n,round(t,3),*key,c(self.p.get_actor_location()),c(self.r.cam.get_camera_location()),v('Life'),a('BastionClass'),v('TotalPulses')])
            note=True
        if note and v('Checkpoint')==7:
            self.timeline.append([n,round(t,3),w,on,c(p.get_actor_location()),c(self.r.cam.get_camera_location()),round(v('BastionRange'),1),round(v('BastionYaw'),2),round(v('BastionPitch'),2),a('BastionClass'),c(a('BastionMark')),a('BastionTracking'),a('BastionRunning'),round(a('BastionCharge'),3),round(a('BastionElapsed'),3),round(a('BastionHitAge'),3),a('BastionScore'),c(a('VanguardHotspot')),round(v('Life'),2)])
        if a('BastionSpent')>len(self.shots):
            self.shots.append(dict(fired=n,time=t,fire_age=v('RaidAge'),wave=w,type=a('BastionPayload'),remaining=r,origin=c(g('Launch')),dest=c(g('Destination')),life=v('Life'),exposed=v('ShieldLoss')))
        if self.shots and a('BastionStrikes')==len(self.shots):
            s=self.shots[-1]
            if 'arrived'not in s:s.update(arrived=n,delay=round(t-s['time'],4),position=c(g('Destination')))
            s['out']=a('BastionScore');s['n']=a('BastionSystems');s.setdefault('wave_score',v('OfflineCount'))
        if w and t>self.tick0+.833:
            self.tick0=t
            self.peak_lock=max(self.peak_lock,len([a for a in self.troops if get(a,'MarkVisible') and not get(a,'Dormant')]))
            self.report['peak_visible_rays']=self.peak_lock
        assert r+g('Spent')==plan.LIMIT and 0<=r<=plan.LIMIT,(r,g('Spent'))
        if on and age>.31 and g('Elapsed')>.06:
            lamps=sum(get(get(self.cannon,'Witness'+str(i)),'visible') and
                      not get(get(self.cannon,'Witness'+str(i)),'hidden_in_game') for i in range(plan.LIMIT))
            # Compare the numeric readout source against the chamber count at
            # every step. Also reject any duplicate count on the retired strip.
            remaining=g('Remaining')
            assert lamps==0 and r==remaining,(lamps,remaining,r,n)
            self.report.setdefault('witness',{})[r]=remaining
        # Conservative swept bore test against the actual path of both teams.
        # Consider every elevation up to 24 degrees and all yaw, even with the
        # actual gun parked elsewhere. A 100 cm envelope encloses the EVA body.
        if w in (1,2,3) and n%max(1,HZ//30)==0:
            rep=self.report.setdefault('bore',dict(cm=99999.,n=0))
            for actor in self.troops:
                if get(actor,'Dormant'):continue
                dx,dy,dz=xyz(actor.get_actor_location()-V(*plan.PIVOT))
                horiz=math.hypot(dx,dy)
                z=min(math.atan2(abs(dz),horiz),math.radians(24.))
                reach=min(1236.,horiz*math.cos(z)+abs(dz)*math.sin(z))
                gap=math.hypot(horiz-reach*math.cos(z),abs(dz)-reach*math.sin(z))-178.
                rep['n']+=1
                if gap<rep['cm']:rep.update(cm=round(gap,3),frame=n,blue=get(actor,'Allied'),id=get(actor,'TacticalId'))
        if GPU:self.capture(n,t)
    def capture(self,n,t):
        p=self.p;v=lambda k:get(p,k);a=lambda k:get(self.node,k)
        w=v('RaidWave');age=v('BastionAge');phase=v('Checkpoint');on=v('OnBastion')
        sh=a('BastionSpent');heat=a('BastionCharge');barrel=a('BastionElapsed');i=a('BastionHitAge')
        flags={'Entry':phase==6 and v('OuterClear')>.916,'Exit':phase==7 and v('TimeOutside')>.20,
          'Gantry':phase==7 and .75<v('TimeOutside')<1.1,'Crew':v('BastionNear') and not on,
          'Board':on and .32<age<.48,'Look':on and .97<age<1.21,
          'Column':on and w==1 and v('RaidAge')>3.39,'Allies':on and w==1 and v('RaidAge')>4.34,
          'Station':on and w==2 and v('RaidAge')>3.54,'Formation':on and w==2 and v('RaidAge')>4.84,
          'Array':on and w==3 and v('RaidAge')>5.81,
          'Third':on and w==3 and v('RaidAge')>6.37,
          'Unclip':v('BastionLeaving')and v('BastionExit')>.251,
          'Break':v('FleetOver')and v('ShockClock')>.77,'After':v('FleetOver')and v('ShockClock')>1.82,
          'Recovery':v('EvacClear')and not v('Rescued')and v('RescueRange')<433.,
          'Return':v('AtReturn')}
        if w in (1,2) and on and sh<w:
            for j,f in enumerate((1.411,1.87,2.33,2.61,2.871,3.023,3.211,3.652,3.933,4.307,4.782,5.178,5.461)):
                flags['Wing'+str(w)+'_'+str(j)]=f<v('RaidAge')<f+.126
        if heat>.001:flags['Charge'+str(sh+1)]=heat>.763
        if sh:
            pref='S'+str(sh)+'_'
            for k,flag in [('Fire',barrel<.061),('Slide',.1<barrel<.187),('Travel',.218<barrel<.293),
                ('Strike',i<.084),('Ring',.163<i<.24),('Burst',.365<i<.48),
                ('Pressure',.619<i<.74),('Tail',.96<i<1.18),('Parts',1.56<i<1.72)]:
                flags[pref+k]=flag
        for name,yes in flags.items():
            if yes and name not in self.images:
                self.images[name]=n
                self.exec0('Shot -nosuffix filename=BS_'+ARG+'_'+name+'.png')
                return
    def fly(self,kc,pt):
        p=self.p;v=lambda k:get(p,k);pos=p.get_actor_location();q=V(*pt)-pos
        size=q.length();basis=[p.get_actor_forward_vector(),p.get_actor_right_vector(),p.get_actor_up_vector()]
        x,y,z=[q.dot(b)for b in basis];z=0. if not z else z
        cam=self.r.cam.get_camera_location()
        if size>138.:
            for key,value in [('MouseX',math.degrees(math.atan2(y,x))),('MouseY',math.degrees(math.atan2(z,math.hypot(x,y))))]:
                if abs(value)>.018:kc[key]=round(max(-56.,min(56.,.37*value/max(.01,v('LookScale')))),4)
        if size<42.:kc['F']=1;return
        speed=min(445.,math.sqrt(max(1.,(size-41.)*426.)),size*1.63)
        dv=q*(speed/size)-v('Inertia')
        for b,(s1,s2) in zip(basis,[('W','S'),('D','A'),('SpaceBar','LeftControl')]):
            s=b.dot(dv)
            if abs(s)>13.:kc[s1 if s>0 else s2]=1
        if size<153. and v('Inertia').length()>size*1.67:kc['F']=1
    def aim(self,kc,spot):
        v=lambda k:get(self.p,k);q=spot-V(*plan.PIVOT)
        dx=math.degrees(math.atan2(q.y,q.x))-v('BastionHeading')
        dy=math.degrees(math.atan2(q.z,math.hypot(q.x,q.y)))-v('BastionTilt')
        gain=.41/(v('LookScale')*(.767-.459*v('BastionScope')))
        for name,value in [('MouseX',dx),('MouseY',dy)]:
            if abs(value)>.012:kc[name]=round(max(-45.,min(45.,gain*value)),4)
        return max(abs(dx),abs(dy))
    def operate(self,n,t,kc):
        v=lambda k:get(self.p,k);a=lambda k:get(self.node,k)
        w=v('RaidWave');q=v('RaidAge');age=v('BastionAge');st=a('BastionSpent')
        if not v('OnBastion'):
            if self.leave:return False
            if v('BastionNear'):kc['E']=1
            else:
                x,y,z=xyz(self.p.get_actor_location())
                if self.slower and w==1 and q<2.64:
                    kc['F']=1
                else:self.fly(kc,(741.,46.,425.) if x<487. and z<314. else (833.,496.,783.))
            return True
        if v('BastionLeaving')or age<.85:return True
        if st==3:
            if a('BastionElapsed')>2.96 and not v('FleetOver'):
                kc['E']=1;self.leave=True
            if v('FleetOver'):self.leave=True
            return True
        if self.core and st==2 and a('BastionElapsed')>2.31 and v('ShieldLoss')<3:
            self.leave=True;kc['E']=1;return True
        if self.slowpan and st==3 and a('BastionElapsed')<1.51:kc['RightMouseButton']=1
        if st==2 and w==2 and ('focus'in ARG.lower() or self.slowpan) and a('BastionElapsed')<(1.19 if self.slowpan else 1.49):
            kc['RightMouseButton']=1
        if st>=w:
            if st==1 and a('BastionElapsed')<3.17:kc['LeftMouseButton']=1
            if st and a('BastionElapsed')>6.5:
                kc['E']=1;self.leave=True
            return True
        if w==2 and (4.24 if self.slowpan else 2.273)<q and (a('BastionCharging')or st<2):kc['RightMouseButton']=1
        if self.slowpan and w==3 and q>4.168 and st<3:kc['RightMouseButton']=1
        if a('BastionCharging')or a('BastionAirborne'):
            if w==1:kc['LeftMouseButton']=1
            return True
        target=None;want=False
        if w in [1,2] and a('VanguardOpen'):
            target=a('VanguardHotspot');want=a('BastionClass')==1
        if w==3:
            slot=7 if self.core else 6
            focus=[obj for obj in self.actors if get(obj,'Squadron')==3 and get(obj,'WingSlot')==slot and get(obj,'Targetable')]
            if focus:target=focus[0].get_actor_location()
            want=a('BastionClass')==(5 if self.core else 4)
        if target:
            diff=self.aim(kc,target)
            if self.slowpan:
                for axis in ('MouseX','MouseY'):
                    speed=27.5/(HZ*v('LookScale')*(.767-.459*v('BastionScope')))
                    if axis in kc:kc[axis]=round(max(-speed,min(speed,kc[axis])),4)
            first=(7.144 if w==1 else 6.916) if self.slower else 5.467
            if diff<1.56 and want and q>(first if w<3 else 6.72)and a('BastionRunning')and t-self.last_attempt>.34:
                kc['LeftMouseButton']=1;self.last_attempt=t
        return True
    def frame(self,n,t):
        v=lambda k:get(self.p,k);a=lambda k:get(self.node,k)
        self.record(n,t)
        if not v('Downed') and v('Checkpoint')==7:
            if self.leave and not self.core and v('RaidWave')==3 and a('BastionSpent')==2 and v('ShieldLoss')<3 and not v('FleetOver'):self.leave=False
            if self.core and v('ShieldLoss')==3 and not v('FleetOver') and a('BastionSpent')==2:self.leave=False
            if v('OnBastion')or (not v('FleetOver')and not self.leave):
                kc={}
                if self.operate(n,t,kc):
                    assert self.first_time is None or t-self.first_time<100.,self.timeline[-4:]
                    assert v('TimeOutside')<16. or v('BastionVisits')>0,self.timeline[-5:]
                    self.select(n,kc);return
        end=super().frame(n,t)
        if end:
            asserts=self.report['assertions']
            expected=[1,2,3,3,3] if self.full_volley else [1,2,3]
            count=len(expected)
            asserts.update(
              correct_magazine=a('BastionSpent')==a('BastionStrikes')==count and a('BastionCount')==plan.LIMIT-count,
              ship_pair=a('VanguardSunk')==get(self.cannon,'FlagHits')==2 and get(self.cannon,'AuxHits')==int(self.full_volley),confirmed_groups=sum(1 for x in self.shots if x.get('out',0)>1)>=2,
              held_fire=[s['wave']for s in self.shots]==expected,
              shield=(a('BastionLast')and get(self.cannon,'CoreHits')==1 if self.core else get(self.cannon,'NodeHits')==3),
              buffered_grip=self.report['handles']['presses']==list(range(1,count+1)) and self.report['handles']['error_mm']<.02,
              mission_credit=(v('FleetScore')==v('OfflineCount') and 13<=v('FleetScore')<=16 and v('BastionCredited')==a('BastionDrones')+a('BastionSystems')),
              counterfire=(not self.slower or a('VanguardSalvos')>=2),
              clear_bore=self.report['bore']['cm']>0.,
              continued=v('AtReturn') and v('Rescued') and v('Reentered'))
            assert all(asserts.values()),(asserts,self.shots)
        return end
