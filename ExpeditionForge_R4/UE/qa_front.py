"""Exercise both freight-apron routes with normal native game controls.

Use host.py front:keys detour:keys --storybreach --pie. To observe a standing
target, or check guide hand-offs, append :watch or :wait. Every observation is
read from the running map. No writes to the pilot, guards, level, or relay.
"""
import qa_raw
from sector import *
from ps_helpers import HATCH,WALK,LOOK
import refrigs as rr
import rg_layout as plan
from math import hypot,atan2,degrees,dist,sin
from rg_breaker import BOX
G=u.GameplayStatics

def loc(a):return xyz(a.get_actor_location())
def near(q):return [round(i,2)for i in q]
def cmove(a):return xyz(a.get_world_location())
def err(a):return (a+180.)%360.-180.

class Case(qa_raw.Case):
    def enter(self):
        super().enter()
        crew=list(G.get_all_actors_of_class(self.r.world,u.Actor))
        self.r.doc.update(inspect=[a.get_class().get_name()for a in crew if 'BP_PS'in a.get_class().get_name()])
        def find(k):return [a for a in crew if a.get_class().get_name()==k.split('/')[-1]+'_C']
        self.d=sorted(find(FOE),key=lambda a:get(a,'TacticalId'));self.g=find(HATCH)[0]
        self.u=find(WALK)[0];self.v=find(LOOK)[0];self.n=find(NODE)[0];self.tr=[]
        self.r.doc.update(trace=self.tr,tiers=[],motion={},marks=[],actors=len(self.d))
        self.old=0;self.st=0
        chains=[]
        for unit,parts in [(self.u,rr.dogs(1)[2]),(self.g,rr.framer(1)[2]),(self.v,rr.moss(1)[2])]:
            for k,(src,parent,*_) in parts.items():
                c=get(unit,k)
                if parent and c.get_attach_parent()!=get(unit,parent):
                    chains.append([k,parent,str(c.get_attach_parent().get_name())if c.get_attach_parent()else 'none'])
        self.r.doc.update(bad_link=chains,machine_samples=[])
        self.side=ACTION=='detour'
        self.rig=next((a for a in crew if a.get_class().get_name()=='BP_PS_CargoInterlocks_C'),None)
        self.r.doc.update(machinery=[],shots_requested=[],guide_angles=[])
        self.mode=TAG.split('-')[2] if TAG.count('-')>=2 else 'play'
        self.event_start=None;self.pause_at=None;self.bus_arm=None;self.charge0=None
        self.previous_trip=(False,False,False,False,0,False,False,False)
        self.r.doc.update(power=[],grid_edges=[],trip_still=[],bus_shots=[])
        self.tripwatch=self.mode in ('fault','faultpause','tripped','dark','tripfast','imperfect')
        if GPU:
            self.outdir=B/'Checks'/'Frames'/TAG
            self.outdir.mkdir(parents=True,exist_ok=True)
            times=[1.1,2.,3.8,4.45,5.1,6.,6.65,7.41,8.,9.,10.,11.2,12.,13.,14.,15.4,16.,17.1,
                   18.2,19.3,20.7,21.5,22.25,23.,24.2,25.3,26.4,27.5,28.7,29.5,30.6,31.43,
                   32.5,33.2,34.5,35.5,36.,37.,38.1,39.2,40.,41.5,43.,45.,47.,49.,51.,53.,55.]
            if self.mode in ('review','truck','radar','guide'):times+=[3.50,4.1,4.75,5.37,5.46,5.65,9.7,12.7,19.9,22.16,26.7,30.12,31.05,36.9,40.65,42.1,43.3]
            if self.mode=='steel':times=[5.4,8.8,18.,21.,24.,26.,28.,30.,32.,34.,36.,38.,40.,42.,44.,46.,48.,50.,52.,54.,56.,58.,60.,62.,64.,66.,68.,70.,72.,74.]
            if self.tripwatch:times=[3.74,4.5,5.28,8.73,9.6,11.9,14.1,16.,18.2,20.3,21.8,23.9,24.5,28.1,34.6,35.4,39.5,42.6]
            if not self.side and self.mode in ('fault','imperfect'):
                # Sample the lead-in and every combat handoff, preserving real inputs.
                times+=list(8.57+.477*k for k in range(36))+list(26.+1.17*k for k in range(25))
            self.stills={int(round(sec*HZ))for sec in times}
        self.path=list(plan.SIDE_PATH if self.side else plan.MAIN_PATH)
        self.inspect_stop={}
        if not self.side and self.mode=='steel':
            self.path=list(plan.MAIN_PATH[:6]+((-3760.,-51.),(-3788.,553.),(-4350.,676.),(-4940.,647.),(-5530.,642.),(-5561.,646.),(-5570.,633.),(-5640.,523.),(-6420.,523.),(-6720.,823.),(-6806.,1280.),(-6734.,805.),(-6573.,21.))+plan.MAIN_PATH[3:])
            self.inspect_stop={7:(-4260.,1139.,253.),8:(-4783.,1122.,204.),9:(-5260.,1022.,113.),
                10:(-5775.,1055.,116.),11:(-5776.,1094.,411.),12:(-5617.,1001.,177.),
                15:(-5995.,1251.,248.),16:(-5998.,1280.,254.),17:(-6100.,1158.,111.)}
        self.waits={};self.wp=1;self.cut_end=None;self.last_charge=0.
        self.shots=[0]*len(self.d);self.impact=[];self.voleys=[];self.stops=[]
        self.guard_samples=[];self.guide_samples=[];self.route=[]
        self.previous=[None]*len(self.d)
        self.motion=[0.]*len(self.d)
        self.seen=[0]*len(self.d)
        self.last_hp=get(self.p,'Life')
        self.lock_id=0;self.until=0.;self.panel=None
        self.r.doc.update(impacts=self.impact,fire=self.voleys,poses=self.guard_samples,
            escort=self.guide_samples,route=self.route,stops=self.stops,mode=self.mode)
        self.checks['squad_bindings']=all(get(self.n,'DockGuard'+str(i+1))==a for i,a in enumerate(self.d))
        self.checks['spawns']=len(self.d)==len(plan.ENEMIES) and dist(loc(self.p)[:2],plan.START[:2])<2.
        counts=[sum(get(a,'SquadNo')==team for a in self.d) for team in (1,2,3)]
        self.r.doc.update(squad_counts=counts,voice_events=[],phase_events=[])
        self.last_voice=0
        self.last_signal=None
        self.checks['squad_counts']=counts==[5,3,2]
        self.checks['squad_order']=[(get(a,'TacticalId'),get(a,'SquadNo')) for a in self.d]==[
            (i,g.team) for i,g in enumerate(plan.ENEMIES,1)]
        self.checks['machine_links']=not chains
    def steer(self,yaw,pitch):
        p=self.p;v=lambda k:get(p,k)
        a=err(yaw-v('LookHeading'));b=pitch-v('LookAngle')
        s=max(.01,v('LookScale'))*(1.-.32*v('Zoom'))
        for key,delta in zip(['MouseX','MouseY'],[a,b]):
            if abs(delta)>.039:self.commands[key]=round(max(-92.,min(92.,delta*.433/s)),4)
        return max(abs(a),abs(b))
    def target(self,cam):
        dist0=2524. if self.wp<len(self.path)-2 else 3998.
        best=None
        for i,a in enumerate(self.d):
            if get(a,'Dormant') or not get(a,'MarkVisible'):continue
            w=get(a,'PanelTorso').get_world_location()
            h=dist(xyz(cam),xyz(w))
            if h>dist0:continue
            hit=u.SystemLibrary.line_trace_single(self.r.world,cam,w,u.TraceTypeQuery.TRACE_TYPE_QUERY1,
                False,[self.p],u.DrawDebugTrace.NONE,True)
            if hit:
                vals=hit.to_tuple() if hasattr(hit,'to_tuple')else hit.break_hit_result() if hasattr(hit,'break_hit_result')else tuple(hit)
                if vals[0] and vals[9]!=a:continue
            best=(i+1,w,h)
            dist0=h
        return best
    def engage(self,n,t,cam):
        v=lambda k:get(self.p,k)
        pick=self.target(cam)
        if v('Reloading'):return False
        if v('ActiveCharge')<1 or (pick is None and v('ActiveCharge')<=6):
            if t>self.last_charge+.32:self.commands['R']=1;self.last_charge=t
            return False
        if pick is None:return False
        tag,w,h=pick
        aim=u.MathLibrary.find_look_at_rotation(cam,w)
        self.pick=tag
        if h>1260.:self.commands['RightMouseButton']=1
        if self.mode in ('new','review','truck','radar','guide','fault','faultpause','tripped','dark','imperfect') and tag!=self.lock_id:
            self.lock_id=tag;self.until=t+.443+.122*(tag%3)
        if self.mode=='imperfect':
            # Exercise genuine misses and recovery, always through mouse input.
            # This deterministic disturbance is test coverage, not a human trial.
            dx=1.754*sin(t*4.73+tag*.97)+.361*sin(t*8.36)
            dz=.661*sin(t*2.21-tag*1.32)+.323*sin(t*11.8)
            if self.steer(aim.yaw+dx,aim.pitch+dz)<1.66 and t>=self.until:
                self.commands['LeftMouseButton']=1
        elif self.steer(aim.yaw,aim.pitch)<max(.57,850./max(1.,h)) and t>=self.until:
            self.commands['LeftMouseButton']=1
        return True
    def travel(self,n,t):
        x,y,z=loc(self.p);v=lambda k:get(self.p,k)
        if self.side and v('AtSwitch') and v('Checkpoint')==1:
            if n%6<2:self.commands['E']=1
            if v('BypassStep')==0:self.wp=max(self.wp,6)
            if v('BypassStep')==1:self.wp=max(self.wp,10)
            return
        while self.wp<len(self.path)-1:
            gx,gy=self.path[self.wp]
            narrow=self.mode=='steel' and 6<=self.wp<19
            if hypot(gx-x,gy-y)>(24. if narrow else 76.):break
            if self.wp in self.inspect_stop:
                stop=self.waits.get(self.wp,0.)
                if not stop:
                    stop=t+1.94;self.waits[self.wp]=stop;self.stops.append([n,round(t,3),self.wp])
                    if GPU:self.stills.update(n+int(round(HZ*s))for s in (.5,.97,1.42,1.77))
                if t<stop:
                    cam=self.r.cam.get_camera_location()
                    aim=u.MathLibrary.find_look_at_rotation(cam,V(*self.inspect_stop[self.wp]))
                    self.steer(aim.yaw,aim.pitch)
                    return
            if self.side and self.wp in (5,9) and v('Checkpoint')==1:
                if v('BypassStep')<(1 if self.wp==5 else 2):break
            if self.mode=='wait' and self.wp in ((1,4,7,11,14) if self.side else (1,3,6,8)):
                end=self.waits.get(self.wp,0)
                if not end:
                    self.waits[self.wp]=t+2.63;self.stops.append([n,round(t,3),self.wp])
                    return
                if t<end:return
            self.route.append([n,round(t,3),self.wp,near((x,y)),v('BypassStep')])
            self.wp+=1
        gx,gy=self.path[self.wp]
        if self.wp==len(self.path)-1 and not get(self.n,'GateClear'):return
        yaw=degrees(atan2(gy-y,gx-x))
        self.steer(yaw,-4.)
        narrow=self.mode=='steel' and 6<=self.wp<19
        if abs(err(yaw-v('LookHeading')))<(12. if narrow else 31.):
            self.commands['W']=1
            if self.mode!='walk' and hypot(gx-x,gy-y)>(222. if narrow else 120.):self.commands['LeftShift']=1
    def drive_stage(self,n,t,cam):
        if get(self.p,'InCut'):
            if n in (8,9)and(self.side or self.mode not in ('play','walk','stills','new','review','truck','radar','guide','fault','faultpause','tripped','dark','tripfast','imperfect')):self.commands['Enter']=1
            return
        if self.cut_end is None:self.cut_end=t;self.r.doc.update(cut_end=t)
        if self.mode=='watch':return
        if self.mode in ('stills','review','truck','steel','dark') and .58<t-self.cut_end<.64:self.commands['F2']=1
        if self.side and GPU and self.mode in ('stills','radar','guide'):
            if self.panel is None and get(self.p,'AtSwitch'):
                self.panel=(n,get(self.p,'BypassStep'))
                self.stills.update((n+14,n+21,n+34))
            if self.panel is not None:
                frame,index=self.panel
                if n-frame<=36:
                    aim=u.MathLibrary.find_look_at_rotation(cam,V(*plan.TERMINALS[index]))
                    self.steer(aim.yaw,aim.pitch)
                    if 16<=n-frame<19:self.commands['E']=1
                    return
                self.panel=None
        if self.mode=='faultpause' and self.pause_at is not None:
            k=n-self.pause_at
            if k<2 or HZ<=k<HZ+2:self.commands['F1']=1
            if k<=HZ+4:return
        if not self.side:
            if t-self.cut_end<2.65:return
            if (self.mode=='tripped' and get(self.p,'OfflineCount')>=2 and
                self.rig and not get(self.rig,'PowerTripped') and
                not get(self.p,'Reloading') and get(self.p,'ActiveCharge')>0):
                if self.bus_arm is None:
                    self.bus_arm=t;self.charge0=get(self.p,'TotalPulses')
                if t-self.bus_arm<1.81 and get(self.p,'TotalPulses')-self.charge0<=1:
                    aim=u.MathLibrary.find_look_at_rotation(cam,V(*BOX))
                    if self.steer(aim.yaw,aim.pitch)<.192:self.commands['LeftMouseButton']=1
                    return
            if self.mode=='tripped' and self.event_start is not None and n-self.event_start<HZ*1.56:
                aim=u.MathLibrary.find_look_at_rotation(cam,V(BOX[0]-102.,BOX[1]-86.,245.))
                self.steer(aim.yaw,aim.pitch)
                return
            if get(self.p,'Checkpoint')==1 and self.engage(n,t,cam):return
        self.travel(n,t)
    def record(self,n,t,cam):
        p=self.p;r=self.r;v=lambda k:get(p,k);tm=round(t,3)
        # Observe the actual audio and gate state changes, including early
        # cancellation on the maintenance route. Do not cause any extra cues.
        voice=v('VoiceCode')
        signal=(v('Checkpoint'),v('FrontZone'),v('BypassStep'),v('InSidePath'))
        if signal!=self.last_signal or voice!=self.last_voice:
            state=dict(seconds=tm,frame=n,age=round(v('StatusAge'),3),step=signal[0],
                       zone=signal[1],switches=signal[2],side=signal[3],losses=v('OfflineCount'))
            if voice!=self.last_voice:r.doc['voice_events'].append(dict(state,code=voice))
            if signal!=self.last_signal:r.doc['phase_events'].append(state)
            self.last_voice=voice;self.last_signal=signal
        if v('TotalHits')>self.old:
            self.old=v('TotalHits');r.doc['tiers'].append(v('MarkTier'))
            r.doc['marks'].append([n,v('TotalPulses'),v('CutInterrupted'),round(v('Life'),1),self.pick])
        if v('Life')<self.last_hp-.1:
            self.impact.append([n,tm,round(self.last_hp,3),round(v('Life'),3),near(loc(p)),near(xyz(get(self.n,'LastHostile')))])
        self.last_hp=v('Life')
        for i,a in enumerate(self.d):
            d=get(a,'Discharges')
            if d!=self.shots[i]:
                self.shots[i]=d
                self.voleys.append([n,tm,i+1,d,get(a,'Confirmed'),near(xyz(get(a,'Erupt'))),near(xyz(get(a,'LaserEnd'))),near(loc(p)),
                    round(get(a,'BurstClock'),4),round(get(self.n,'ThreatTime'),4),round(get(self.n,'SequenceTime'),4),
                    near(xyz(get(self.n,'LastHostile')))])
            now=loc(a)
            if self.previous[i]:self.motion[i]+=dist(self.previous[i],now)
            self.previous[i]=now
            if get(a,'MarkVisible'):self.seen[i]+=1
        if self.tripwatch and self.rig:self.observe_circuit(n,t)
        if n%max(1,HZ//5)==0:
            self.tr.append([tm,v('Checkpoint'),near(loc(p)),near(xyz(cam)),near([v('LookHeading'),v('LookAngle')]),
                round(v('Life'),1),v('TotalPulses'),v('OfflineCount'),round(v('ObjectiveRange')),get(self.n,'GateClear'),
                self.wp,v('FrontZone'),v('InSidePath'),v('BypassStep'),v('AtSwitch'),v('ActiveCharge'),v('Reloading'),self.pick,
                v('PrioritySlot'),near(xyz(v('TargetSpot')))])
            r.doc['motion'][n]=[near(loc(self.u)),near(loc(self.g)),near(cmove(get(self.g,'SlideR'))),
                round(get(self.n,'GateAlpha'),3),near(cmove(get(self.u,'Chassis')))if hasattr(self.u,'chassis')else None]
            if self.rig:
                self.r.doc['machinery'].append([tm,round(get(self.rig,'CraneTime'),3),
                    near(cmove(get(self.rig,'Suspended'))),
                    *[round(get(self.rig,'Lever'+k).get_world_rotation().pitch,2)for k in ('0','1')]])
            self.guard_samples.append([tm,*[[*near(loc(a)),round(get(a,'Integrity'),2),get(a,'ClearSight'),
                get(a,'Alert'),get(a,'Focusing'),get(a,'MarkVisible'),get(a,'PostNo'),get(a,'Dormant'),
                round(get(a,'GaitWeight'),3),round(get(a,'FoldWeight'),3),get(a,'ContactIndex'),get(a,'LockedSuit'),
                round(get(a,'DownTime'),3)]for a in self.d]])
        if n%max(1,HZ//12)==0:
            d0=loc(self.u);g0=loc(self.g)
            # Heading recorded from the real camera, including recoil and ADS.
            if self.mode=='guide' or (GPU and self.tripwatch):
                try:
                    target=u.MathLibrary.find_look_at_rotation(cam,V(d0[0],d0[1],d0[2]+101.))
                    facing=r.cam.get_camera_rotation();fov=r.cam.get_fov_angle()
                    self.r.doc['guide_angles'].append([n,tm,round(err(target.yaw-facing.yaw),3),
                        round(target.pitch-facing.pitch,3),round(fov,2),round(v('Zoom'),3),v('InCut')])
                except Exception as e:self.r.doc['guide_measure_error']=str(e)
            r.doc['machine_samples'].append([tm,*[round(cmove(get(self.u,'Drive'+j))[2]-d0[2],4)for j in ['FL','FR','BL','BR']],
                *[round(cmove(get(self.g,'Foot'+j))[2]-g0[2],4)for j in ['L','R']],near(cmove(get(self.u,'OpticalHead'))),
                near(cmove(get(self.v,'Optics'))),near(cmove(get(self.g,'Scanner'))),round(get(self.u,'Bank'),2),round(get(self.g,'StateValue'),3)])
            self.guide_samples.append([tm,*near(d0),round(self.u.get_actor_rotation().yaw,1),*near(loc(p)),
                get(self.u,'WaitingForPilot'),get(self.u,'ChangingLane'),get(self.u,'InAisle'),
                get(self.n,'GuideAtPanel'),get(self.n,'GuideStep'),get(self.u,'Awake'),
                round(get(self.u,'ApproachSpeed'),1),near(xyz(get(self.n,'GuideSpot')))])
    def frame(self,n,t):
        p=self.p;r=self.r;v=lambda k:get(p,k)
        x,y,z=loc(p);cam=r.cam.get_camera_location()
        self.commands={};self.pick=0
        self.drive_stage(n,t,cam)
        self.select(n,self.commands)
        self.record(n,t,cam)
        if GPU and n in self.stills:
            out=self.outdir/('%05d.png'%n)
            u.SystemLibrary.execute_console_command(r.world,'Shot -nosuffix filename="'+out.as_posix()+'"',r.pc)
            r.doc['shots_requested'].append([n,round(t,3),near(loc(p)),near(xyz(cam)),self.pick,v('CleanView')])
        if v('Downed') or (v('CanSync') and v('Checkpoint')==3 and x>-677.)or t>(32. if self.mode=='watch'else 93.):
            self.select(n,{})
            r.doc.update(total=v('TotalPulses'),hits=self.old,life=v('Life'),side=v('SideRoute'),
                clear=v('ClearedFront'),step=v('Checkpoint'),reach=v('CanSync'),lost=v('Downed'),
                camera=near(xyz(cam)),gate=get(self.n,'GateClear'),losses=v('OfflineCount'),shots=self.shots,
                contacts=[get(a,'Confirmed')for a in self.d],seen=self.seen,movement=near(self.motion),
                posts=[get(a,'PostCount')for a in self.d],disabled=[get(a,'LockedSuit')for a in self.d],
                gone=[get(a,'Dormant')for a in self.d],clips=[get(a,'ContactIndex')for a in self.d],
                end_near=near(loc(p)),final_wp=self.wp)
            self.checks['guard_fire']=sum(self.shots)>0
            if self.tripwatch:self.circuit_checks()
            self.checks['native_controls']=not v('UseFrameInput')
            if self.mode!='watch':
                self.checks['arrived']=v('CanSync')and v('Checkpoint')==3 and get(self.n,'GateClear')
                if self.side:
                    self.checks['resolution']=v('SideRoute') and v('BypassStep')==2 and v('OfflineCount')==0 and v('TotalPulses')==0
                else:
                    self.checks['resolution']=v('ClearedFront') and v('OfflineCount')==len(plan.ENEMIES) and not v('SideRoute')
                self.checks['safe']=not any(get(a,'MarkVisible')or not get(a,'Dormant') for a in self.d)
            else:
                self.checks['damage']=len(self.impact)>=2
                self.checks['hold']=max(dist(q[1:4],plan.DOG) for q in self.guide_samples)<2.
            return True


    def observe_circuit(self,n,t):
        actor=self.rig
        q=lambda k:get(actor,k)
        h=lambda k:get(self.d[3],k)
        age=round(q('BreakerAge'),5)
        paused=get(self.n,'Paused')
        doc=self.r.doc
        now=(h('BusAttempt'),h('BusAiming'),h('BusReleased'),h('BusSpent'),q('TripSource'),
             q('CoverLanded'),q('BreakerQuiet'),paused)
        if now!=self.previous_trip:
            row=[n,round(t,5),*now,age,near(loc(self.p)),near(xyz(h('LaserEnd'))),near(xyz(get(self.p,'RayEnd')))]
            doc['grid_edges'].append(row)
            if now[2] and not self.previous_trip[2]:doc['bus_shots'].append(row)
            self.previous_trip=now
        if self.event_start is None and q('PowerTripped'):
            self.event_start=n
            if GPU:
                for j in range(34):self.stills.add(n+round(j*HZ/20.))
        if self.pause_at is None and self.mode=='faultpause' and age>.267:self.pause_at=n+2
        if q('PowerTripped') and n-self.event_start<3.5*HZ:
            p=near(cmove(q('BreakCover')));r=q('BreakCover').get_world_rotation()
            lights=[round(get(q(k),'intensity'),3)for k in ['WorkBulb','ShortLamp','FloorFire','CarriageGlow']]
            sparks=[near(cmove(q('Swarf%02d'%j))) for j in range(14)
                if not get(q('Swarf%02d'%j),'hidden_in_game')]
            doc['power'].append([n,round(t,4),age,paused,p,near([r.roll,r.pitch,r.yaw]),
                len(sparks),min([s[-1] for s in sparks],default=0.),
                round(q('CraneTime'),4),near(cmove(q('Suspended'))),*lights,q('CircuitPaused')])
    def circuit_checks(self):
        d=self.r.doc;q=lambda k:get(self.rig,k)
        d.update(trip=q('TripSource'),current=get(self.d[3],'BusReleased'),trips=q('TripCount'),
                 break_quiet=q('BreakerQuiet'),box_contact=q('ContactTravel'))
        self.checks['once']=q('TripCount')<=1
        if self.mode=='tripped':
            self.checks['manual']=q('TripSource')==1 and not get(self.d[3],'BusReleased')
        if self.mode in ('fault','faultpause','dark')and not self.side:
            self.checks['line']=q('TripSource')==2 and get(self.d[3],'BusReleased')
        if self.mode=='faultpause':
            paused=[row for row in d['power'] if row[3]]
            self.checks['sound_paused']=all(r[-1] for r in paused)and not d['power'][-1][-1]
            self.checks['circuit_paused']=len(paused)>=HZ*.7 and len({r[2]for r in paused})==1
        if q('PowerTripped'):
            self.checks['settle']=q('BreakerQuiet') and q('CoverLanded')
            self.checks['sparks']=any(r[6]>4 for r in d['power']) and d['power'][-1][6]==0
            self.checks['ground']=all(r[4][2]>=1.5 for r in d['power'])
            self.checks['off']=max(d['power'][-1][10:14])<.02

