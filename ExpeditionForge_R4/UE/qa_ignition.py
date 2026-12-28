"""Input-only ignition inspection. Verify active components, grip clock, loaded state and arc targets."""
import qa_raw,math
from ps_bore import *
G=u.GameplayStatics
def rounded(p):return [round(t,4)for t in xyz(p)]
def wrap(x):return (x+180.)%360.-180.
class Case(qa_raw.Case):
    def enter(self):
        super().enter();w=self.r.world
        crew={a.get_class().get_name():a for a in G.get_all_actors_of_class(w,u.Actor)}
        self.act=crew['BP_PS_Commutator_C'];self.relay=crew['BP_PS_Relay_C']
        self.arm=get(self.act,'SwitchHand');self.rod=get(self.act,part('Handle'))
        self.rotor=get(self.act,part('UpperRotor'))
        self.clip=0;self.state=-1;self.fromDeck=False;self.inBench=False;self.final=False
        self.old=-1;self.fire=0;self.last=0;self.stable=0;self.heading=0
        self.r.doc.update(menu=[],states=[],trail=[],clock=[],errors=[],choices=[],evidence={},init=get(self.p,'HasBurn'),frameRate=HZ)
    def frame(self,n,t):
        r=self.r;doc=r.doc;v=lambda k:get(self.p,k)
        x,y,z=xyz(self.p.get_actor_location());s=v('Checkpoint');a=v('CutAge');k=v('CutID')
        ks={};down=lambda key:ks.update({key:1.})
        def tap0(key):
            if n-self.last>4:self.last=n;down(key)
        if s!=self.state:
            doc['states'].append([n,round(t,3),s,round(x),round(y),round(z),v('HasBurn'),v('SavedArc')])
            self.state=s;self.entered=t
        elapsed=t-self.entered
        if v('InCut'):
            self.clip=k
            if ARG=='skip' and a>.481:tap0('Enter')
            if k==71:
                ang=self.rod.get_actor_rotation().pitch
                pose=float(self.arm.get_position())
                def q(a0,b0):
                    p=max(0.,min(1.,(a*30.+1.-a0)/(b0-a0)));return p*p*(3.-2.*p)
                err=ang-(32.-50.*q(39.,76.)*(1.-q(102.,135.)))
                if a<4.72:doc['clock'].append([n,round(a,6),round(ang,4),round(pose,6),round(abs(err),6),not get(self.arm,'hidden_in_game')])
                if a>2.5:self.fire+=1
            else:self.final=True
        elif s==0:
            if v('CanSync'):tap0('E')
            else:
                if x<-3262.:down('W')
                if y<-102.:down('D')
        elif s==2:
            if self.final:pass
            elif ARG=='return':
                if not v('GarageWithin'):down('S')
            elif ARG=='watch':
                if v('ExitWithin'):tap0('E')
                else:
                    if y>-143.:down('A')
                    if y<-199.:down('D')
                    if y<-135.:down('W')
            else:
                if v('ChartWithin')and elapsed>.4:tap0('E')
                elif elapsed>.27:
                    yaw=r.cam.get_camera_rotation().yaw
                    dx=-3038.-x;dy=429.-y
                    dx,dy=dx*math.cos(math.radians(yaw))+dy*math.sin(math.radians(yaw)),-dx*math.sin(math.radians(yaw))+dy*math.cos(math.radians(yaw))
                    if y<142. and x<-3156.:down('D')
                    elif x< -3107. and y>=139.:
                        down('W')
                        if y>206.:down('A')
                    else:
                        if dx>19.:down('W')
                        elif dx< -19.:down('S')
                        if dy>24.:down('D')
                        elif dy< -24.:down('A')
        elif s==3:
            self.inBench=True
            doc['menu'].append([n,v('GoRight'),v('CourseStepping'),v('CourseSelect'),round(v('ChartAge'),3),v('CourseAim'),v('PressUse'),v('InBriefing')])
            if not doc['choices'] or doc['choices'][-1]!=v('CourseSelect'):doc['choices'].append(v('CourseSelect'))
            if elapsed>.49:
                if elapsed>3.:tap0('E')
                elif (len(doc['choices'])<3 if ARG=='tap' else v('CourseSelect')!=3):
                    if n%19<(1 if ARG=='tap' else 8):down('D')
                else:tap0('E')
        elif s==4:
            d=v('CourseAim')-v('CourseActual')-.166*v('CourseRate')
            if abs(d)>.044:down('D'if d>0 else'A')
            elif v('CourseStable')>=.999:tap0('E')
        elif s==5:
            if elapsed>.421:tap0('E')
        elif s==6:
            if elapsed>.675:tap0('Enter')
        if n%5==0:
            cam=r.cam.get_camera_location()
            doc['trail'].append([n,s,v('InCut'),round(v('CutAge'),2),*[round(i)for i in(x,y,z)],rounded(cam),round(r.cam.get_camera_rotation().yaw,2),round(v('ObjectiveRange'),1),v('CanSync'),v('ChartWithin'),v('GarageWithin'),v('ExitWithin'),v('CourseSelect'),round(v('CourseActual'),4),round(v('CourseStable'),4),round(self.rotor.get_actor_rotation().yaw,1),round(get(self.relay,'CoreTemp'),2),round(self.rod.get_actor_rotation().pitch,2),v('HasBurn'),v('LogOK')])
        if self.final and s==2 or ARG=='return' and s==2 and v('GarageWithin')or t>69. or s==0 and elapsed>18. or s==2 and elapsed>18. or s==3 and elapsed>9.:
            self.select(n,{})
            doc.update(exit=s==2 and (self.final or v('GarageWithin')),passage=v('Passage'),saved=v('LogOK'),savedCourse=v('SavedCourse'),savedArc=v('SavedArc'),advance=v('HasBurn'),final=self.final)
            doc['evidence'].update(clockError=max([abs(t[1]-t[3])for t in doc['clock']]or[0.]),angleError=max([t[4]for t in doc['clock']]or[0.]))
            return True
        self.select(n,ks)

