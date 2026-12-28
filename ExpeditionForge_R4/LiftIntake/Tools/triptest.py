from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

from walklift import *
class Integral(Lift):
    def enter(self,w):
        super().enter(w)
        self.stage_id=-1;self.in_pause=None;self.latency=0;self.focus=-1
        self.on_hold=set();self.measures=[];self.waits=[]
        self.gi=G.get_game_instance(self.w)
        self.data['custom']=self.measures
        self.data['stops']=self.waits
        v=lambda k:get(self.p,'B4'+k)
        if 'role'in self.plan:
            from rolecheck import Rider
            self.rider=Rider(self)
        if 'measure'in self.plan:
            sys.path.insert(0,str(B/'RigLab/B4'))
            from b4_measure import Measure
            self.measure=Measure(w,self.p,NAME,HZ)
        self.flag('ValidRefs',v('Linked')and v('Errors')==0)
        self.flag('Agent',v('Run')==1)
        self.flag('NoAward',not v('Ticket')and not get(self.gi,'LiftAuthorized'))
        self.flag('OriginalRole',len(G.get_all_actors_of_class(w,u.Character))==1)
    def exercise(self,i,t,n,keys,shot,final):
        x=lambda k:get(self.p,k)
        v=lambda k:x('B4'+k)
        a=lambda k:get(self.gi,'Lift'+k)
        f=x('FlightTime');p=bool(G.is_game_paused(self.w))
        self.flag('OnDuty',self.assertions.get('OnDuty',True) and i==a('Stage')and v('Messages')==a('StageChanges')==i+1 and v('Run')==a('Serial')and a('Active'))
        if hasattr(self,'rider'):self.rider.inspect()
        if hasattr(self,'measure'):
            self.measure.sample()
            if final:self.data['geometryCapture']=self.measure.save()
        if 'linger'in self.plan:
            if i==4:
                shot('Strip_Flight',f>1.95)
                shot('Strip_Clean',f>3.075)
            if i==5:
                if 4.0<t<16.15:keys.pop('E',None)
                if 5.<t<15.:
                    self.flag('EarthWait',self.assertions.get('EarthWait',True)and x('ArrivalDoor')>=.9999 and x('Harness')>.999)
                if 6.8<t<6.9:keys['V']=1
                shot('Strip_Window',t>10.77);shot('Strip_Earth',t>14.62)
                if 16.15<=t<16.23:keys['E']=1
            if i==7:
                if t<12.67:keys.pop('W',None)
                if 9.5<t<10.0:keys['Equals']=1
                if 12.11<t<12.45:keys['BackSpace']=1
                shot('Strip_Float',t>9.15)
                shot('Strip_Gain',t>9.78)
                shot('Strip_Quiet',t>11.79)
                shot('Strip_Portal',t>15.67)
                if t<12.68:final=False
                else:final=bool(self.rows[-1][4]<-890. or t>23.)
        if i==6 and 'rise'in self.plan:
            astand=x('StandAge')
            if 2.4<astand<3.1:
                self.data.setdefault('risingFrames',[]).append([n,round(astand,5),self.campos,self.camrot])
                for j,sec in enumerate((2.48,2.555,2.625,2.69,2.785,2.865)):
                    shot('17b_Rise_%d'%j,astand>sec-1./HZ)
        if i==4 and 'release'in self.plan:
            if 6.57<f and not hasattr(self,'startDip'):
                self.startDip=n
            if hasattr(self,'startDip'):
                age=(n-self.startDip)/HZ
                if age<1.122:keys['R']=1
                shot('Tail_0_Full',.794<age<.95)
                shot('Tail_1_Down',1.090<age<1.145)
                shot('Tail_2_Reset',1.36<age<1.53)
                if age<2.1:
                    self.data.setdefault('cancelRetry',[]).append([n,x('RestartHold'),v('TailAge'),f,v('Away')])
                    self.flag('CancelNoLoad',self.assertions.get('CancelNoLoad',True) and not v('Away')and v('Run')==1)
                if 1.9<age<2.03:
                    self.flag('Restored',x('RestartHold')<.001 and v('TailAge')==0. and max(z[2] for z in self.data['cancelRetry'])>0.)
        if i!=self.stage_id:
            self.stage_id=i
            self.measures.append([n,i,v('Messages'),a('StageChanges'),a('Notifications'),a('Active'),v('Ticket'),x('LookGain')])
        if i==7 and 'berth'in self.plan and 'settled'not in self.data and t>.08:
            def info(a):
                c=a.static_mesh_component
                return dict(label=a.get_actor_label(),hidden=bool(get(a,'hidden')),visible=get(c,'visible'),
                    xyz=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d()),rpy=rpy(a.get_actor_rotation()))
            self.data['settled']={a.get_name():info(a)for a in G.get_all_actors_of_class(self.w,u.StaticMeshActor)
                if a.static_mesh_component.static_mesh and '/LFT/'in path(a.static_mesh_component.static_mesh)}
        if i==7 and v('Inside'):
            self.flag('LocalBounds',not v('Leaving') and not a('Handoff')and x('ArrivalDoor')>=.9999)
        if i==4 and 'breaks'in self.plan:
            if self.in_pause is None:
                for j,target in enumerate([4.9,12.4,26.3,30.61,40.37]):
                    if j in self.on_hold or f<target:continue
                    self.on_hold.add(j)
                    self.in_pause=dict(index=j,start=n,fKey=f,preWorld=self.time,preCam=x('LensIndex'),hold='F1'if j%2==0 else'H',real=n/HZ)
                    self.waits.append(self.in_pause);break
            if self.in_pause is not None:
                b=self.in_pause;j=b['index'];age=(n-b['start'])/HZ;current='Stop'+str(j)
                if age<.071 or 1.47<age<1.56:keys[b['hold']]=1
                if .41<age<.62:keys['C']=1;keys['E']=1;keys['W']=1;keys['V']=1
                if age>.26 and 'freeze'not in b:b.update(freeze=f,world=self.time,paused=p,ui=v('Paused'),cam=x('LensIndex'),on=n)
                if .29<age<1.431:
                    self.flag(current,self.assertions.get(current,True)and p and v('Paused')and abs(self.time-b['world'])<.00015 and abs(f-b['freeze'])<.00015 and x('LensIndex')==b['preCam'])
                    if j in [1,3]:shot('Pause_'+str(j),age>.84)
                    b.update(last=n,lastTime=self.time)
                if age>1.58 and not p and not v('Paused')and 'back'not in b:b.update(back=n,ft=f)
                if age>2.03:
                    self.flag(current+'Exited',not p and not v('Paused')and f-b['freeze']>.18)
                    b.update(end=n,endworld=self.time,post=f,endpause=p)
                    if p:raise RuntimeError('Could not unpause: '+str(b))
                    self.in_pause=None
        if i==4 and 'gain'in self.plan:
            if 1.3<f<1.65:keys['Equals']=1
            if 2.17<f<2.32:self.flag('Plus',abs(x('LookGain')-1.782)<.01)
            if 2.46<f<2.83:keys['BackSpace']=1
            if 3.1<f<3.3:self.flag('Reset',abs(x('LookGain')-1.32)<.01)
        if i==4 and 'silentHUD'in self.plan:
            if 6.5<f<6.51 or 11.88<f<11.90:keys['F2']=1
        if i==4 and 'quick'in self.plan:
            if 12.13<f<12.38:self.flag('TapCamera',x('LensIndex')==1)
            if 16.06<f<16.54:self.flag('ThirdCam',x('LensIndex')==3)
        if final:
            self.flag('PreviewNoWrite',not a('Handoff')and a('Acknowledgements')==0 and not v('Issued')and not v('Leaving')and v('Inside'))
        return final
if os.environ['POLAR_ACTION']=='triptest':
    session=Integral()
    try:session.boot()
    except Exception:
        session.error=traceback.format_exc();session.release();raise

