"""Boundary and retry test for both pressure leaves. This deliberately sets
one station-dispatch bit to isolate the return door from fleet timing. The
end-to-end test is separate and does not write any world state.
"""
from sector import *
from rv_plan import RESCUE
class Case:
    def __init__(self,r):
        self.r=r;self.flow=[];self.tests={};self.mark=-1;self.age=0;self.task=0;self.entered=False;self.previous=0.
        r.doc.update(checks=self.tests,log=self.flow,maxOverlap=0.,fixture='force dispatch signal Severed after actual exit and no-rescue tests')
    def prepare(self):
        b=load(NODE)
        for key in ('Severed','Losses'):BL.set_blueprint_variable_instance_editable(b,key,True)
        build(b)
    def test(self,k,pass0,*w):
        if k in self.tests:return
        self.tests[k]=[bool(pass0),*w]
        assert pass0,(k,w)
    def enter(self):
        self.p=self.r.pawn;self.rel=get(self.p,'RouteNode');self.r.drive('Run',1.)
    def jump(self,p,face=0.):
        self.p.set_actor_location_and_rotation(V(*p),R(yaw=face),False,True)
    def frame(self,n,t):
        v=lambda k:get(self.p,k)
        s=v('Checkpoint');pos=xyz(self.p.get_actor_location());x,y,z=pos
        value=max(self.r.doc['maxOverlap'],min(v('InnerClear'),v('OuterClear')))
        self.r.doc['maxOverlap']=value
        assert value<.016,(s,value)
        if s!=self.mark or (n%int(HZ*.2)==0 and s in (4,5,6,7,8,9,10)):
            self.flow.append([n,s,self.task,*[round(q,1) for q in pos],str(v('RaidWave')),round(v('DoorFade'),2),round(v('InnerClear'),2),round(v('OuterClear'),2),v('PassedAft'),v('PassedOuter'),v('HasClearance'),round(v('ThroatRadius'),2),round(v('CaptureAge'),2),v('Rescued')])
        if s!=self.mark:self.mark=s;self.when=t
        assert t<60. and t-self.when<26.,self.flow[-5:]
        def point(p):
            self.r.drive('Brake');self.jump(p)
        def done(step):
            self.task=step;self.age=t
        def delay(sec):return t-self.age>sec
        if s<=1:self.r.drive('Run',1.)
        elif s==2:
            if v('NearHatch'):self.r.drive('Tap Brake')
            else:self.r.drive('',1.)
        elif s==4:self.r.drive('Run',1.)
        elif s==5:
            if not self.entered:
                self.test('sealed after aft crossing',v('PassedAft') and v('InChamber')and v('HasClearance')and -682.<x<-150.,pos)
                self.entered=True
            self.r.drive()
        elif s==6:self.r.drive('Run',1.)
        elif s==7:
            k=self.task
            if k==0:
                self.test('exited before combat',x>170. and not v('Rescued')and v('HasOutside'),pos)
                self.r.drive('Brake')
                if v('RaidWave')==1:done(1)
            elif k==1:
                point((-451.,-2064.,-1211.));self.r.drive('Tap Brake')
                if delay(.7):done(2)
            elif k==2:
                self.test('cannot seal by crossing plane alongside hull',s==7 and not v('InChamber')and not v('BoardingRequested'),pos)
                point((230.,0.,177.));self.r.drive('Tap Brake')
                if delay(.58):done(3)
            elif k==3:
                self.test('locked while teammate stranded',not v('NearHatch')and not v('Reentered')and not v('BoardingRequested'))
                if v('RaidWave')==3 or v('FleetOver'):done(4)
                else:
                    # This isolated test bypasses the encounter via a dispatch
                    # signal after both negative passage tests have passed.
                    def setlive(a,k,value):a.set_editor_property(k,value,notify_mode=u.PropertyAccessChangeNotifyMode.NEVER)
                    setlive(self.rel,'Severed',True)
                    setlive(self.rel,'Losses',9)
            elif k==4:
                point(RESCUE)
                if v('AtMooring'):self.r.drive('Tap Brake');done(5)
            elif k==5:
                self.test('link requires use',v('Rescued')and v('EvacClear'))
                point((-410.,-913.,-1191.));self.r.drive('Tap Brake')
                if delay(.75):done(6)
            elif k==6:
                self.test('no passive entry after rescue',not v('InChamber') and not v('BoardingRequested')and not v('NearHatch'),pos)
                point((173.,191.,177.));self.r.drive('Tap Brake')
                if delay(.41):done(7)
            elif k==7:
                self.test('outside rim excluded',not v('NearHatch') and not v('BoardingRequested'),pos)
                point((286.,0.,177.))
                if v('NearHatch'):self.r.drive('Tap Brake');done(8)
        elif s==8:
            k=self.task
            self.test('entry is deliberate',k>=8 and v('Rescued') and v('BoardingRequested'),k,pos)
            if k==8:
                point((280.,0.,177.))
                if v('OuterClear')>.987:done(9)
            elif k==9:
                point((-501.,-2046.,-1778.))
                if delay(.47):done(10)
            elif k==10:
                self.test('outboard with outer open',not v('PassedOuter')and not v('InChamber')and v('OuterClear')>.98,pos)
                point((269.,0.,177.))
                if delay(.35):done(11)
            elif k==11:
                if x>-35.:self.r.drive('',-1.)
                else:self.r.drive('Run',1.);done(12)
            elif k==12:
                if x<134.:self.r.drive('Run',1.)
                else:done(13)
            elif k==13:
                self.test('cross and back out',not v('PassedOuter') and not v('HasClearance') and v('OuterClear')>.98,pos)
                self.r.drive('Run',-1.);done(14)
            else:self.r.drive('Run',-1.)
        elif s==9:
            if self.task==14:
                self.test('whole capsule before repressurization',v('PassedOuter')and v('HasClearance') and v('InChamber') and -682.<x<-150.,pos)
                done(15)
            self.r.drive()
        elif s==10:self.r.drive('Run',-1.)
        elif s==11:
            self.test('retry and reach aft',self.task==15 and v('Reentered')and x<-1038. and v('ShellPressure')>.99,pos)
            self.r.drive('Run',-1.)
            if v('AtReturn'):
                self.test('return unlocked',v('Rescued')and v('CanSync')and x<-3000.,pos)
                return True

