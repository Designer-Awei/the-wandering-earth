"""Real input only, native level sequence evaluation, cabin lock, two-way transfer."""
import qa_raw
from ps_trip import *
G=u.GameplayStatics
def rounded(q):return [round(float(n),1)for n in xyz(q)]
def vec(a):return rounded(a.get_actor_location())
class Case(qa_raw.Case):
    def enter(self):
        super().enter();w=self.r.world
        crew={a.get_class().get_name():a for a in G.get_all_actors_of_class(w,u.Actor)}
        self.cabin=crew['BP_PS_Climber_C'];self.n=crew['BP_PS_Relay_C']
        self.seq=get(self.cabin,'CabinSequence')
        self.player=self.seq.sequence_player
        ls=G.get_all_actors_of_class(w,u.StaticMeshActor)
        self.land=next(a for a in ls if a.get_actor_label()=='District' or a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name().endswith('_District'))
        self.k=get(self.p,'Chapter');self.old=-1
        self.r.doc.update(petal=[],ch=self.k,trail=[],states=[],unit=self.cabin.get_name(),seq=self.seq.get_name())
    def frame(self,n,t):
        r=self.r;doc=r.doc;v=lambda k:get(self.p,k)
        x,y,z=vec(self.p);s=v('Checkpoint');d=v('TransitTime')
        skip=ACTION=='express'
        keys={}
        if s!=self.old:
            doc['states'].append([n,s,[x,y,z],vec(self.land)])
            self.old=s;self.at=t
        if s==0:
            if not v('CanSync'):
                if x<-212.:keys['W']=1.
                elif y>-101.:keys['A']=1.
            elif n%6<2:keys['E']=1
        if s==1:
            if 2.<d<2.6:keys['MouseX']=26.
            if skip and 3.31<d<3.44:keys['Enter']=1.
        if s==2 and v('CanSync') and n%6<2:keys['E']=1
        if s==3 and not v('CanSync'):keys['W']=1
        self.select(n,keys)
        if n%10==1:
            if v('InCut') or s==2:
                doc['petal'].append([n,v('CutID'),round(v('CutAge'),5),rounded(get(self.cabin,'FallingPetal').get_world_location()),rounded(r.cam.get_camera_location()),not get(get(self.cabin,'Watchstander'),'hidden_in_game'),get(self.n,'HatchOpen')])
            time0=self.player.get_current_time()
            try:frame=time0.time.frame_number.value
            except Exception:
                try:frame=get(get(get(time0,'time'),'frame_number'),'value')
                except Exception:frame=str(time0)[:80]
            doc['trail'].append([round(t,2),s,[x,y,z],rounded(r.cam.get_camera_location()),round(r.cam.get_camera_rotation().yaw,1),
                round(v('ObjectiveRange'),1),round(get(self.n,'GateAlpha'),2),round(d,2),get(self.n,'Boarded'),frame,vec(self.land)[2],self.player.is_playing()])
        if s==3 and v('CanSync') or t>56. or s==0 and t>6. or s>=2 and t-self.at>9. or skip and s==1 and t>8.:
            self.select(n,{})
            doc.update(exit=bool(v('CanSync')and s==3),end=[s,x,y,z],land=vec(self.land),seat=v('SeatYaw'),phase=get(self.n,'Phase'),passage=v('Passage'))
            return True

