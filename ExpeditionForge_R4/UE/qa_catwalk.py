"""Non-saving exterior lens scout. Operates only in the private editor copy."""
from core import *
G=u.GameplayStatics
def candidates():
    low=(-45.,-260.,278.)
    high=(-45.,-35.,632.)
    left=(-68.,-500.,276.)
    return [
    ((-1220,-3030,-190),left,67),((-1250,-2710,72),low,76),
    ((-2090,-1957,1000),low,72),((-1250,-2060,1100),high,80),
    ((-1170,-2140,1780),high,73),((-1920,2040,700),low,69),
    ((665,-2500,166),low,80),((377,-2280,-295),left,76),
    ((-1455,-1752,-270),left,68),((-995,-1772,-834),low,84),
    ((-854,-1634,-401),high,74),((-1017,-2130,450),low,80),
    ((-1157,2720,54),low,71),((-1970,1870,-99),low,68),
    ((-2270,2536,1956),high,64),((672,2034,433),high,75),
    ((3052,-4620,2507),low,60),((3248,3521,1666),high,58),
    ((-2808,-3694,2297),low,55),((-2741,3254,1768),low,61),
    ((-595,1811,2011),high,80),((853,-1075,-130),(-87.,-320.,382.),91),
    ((778,716,-48),(0.,45.,339.),82),((-1031,-1118,1281),high,79)]
class Case:
    def __init__(self,r):
        self.r=r
        self.views=candidates()
        alt=B/'Checks'/('lenses_'+TAG.rsplit('-',1)[-1]+'.json')
        if alt.exists():self.views=read(alt)
        self.shots=[]
        self.r.doc['shots']=self.shots
    def prepare(self):
        assert 'BatteryPSBuild' in str(E) and MAP.endswith('L_Breach') and GPU
        cam=ACTORS.spawn_actor_from_class(u.CameraActor,V(-1255,-2041,500),R())
        cam.set_actor_label('RecceRig')
        self.name=cam.get_name()
    def cmd(self,s):
        u.SystemLibrary.execute_console_command(self.r.world,s,self.r.pc)
    def enter(self):
        r=self.r
        choices=list(G.get_all_actors_of_class(r.world,u.CameraActor))
        self.cam=next(c for c in choices if c.get_name()==self.name)
        r.pc.set_view_target_with_blend(self.cam,0.)
        self.cmd('showhud')
        props(self.cam.camera_component,constrain_aspect_ratio=False)
    def frame(self,n,t):
        r=self.r
        j=max(0,n-42)//14
        if j>=len(self.views):return n>42+len(self.views)*14+12
        a,b,f=self.views[j]
        if n==0 or (n-42)%14==0:
            loc=V(*a)
            self.cam.set_actor_location_and_rotation(loc,u.MathLibrary.find_look_at_rotation(loc,V(*b)),False,True)
            self.cam.camera_component.set_field_of_view(float(f))
            r.pc.set_view_target_with_blend(self.cam,0.)
        if n>=42 and (n-42)%14==11:
            label=TAG+'_%02d'%j
            actual=xyz(r.cam.get_camera_location())
            self.shots.append(dict(id=label,lens=[a,b,f],actual=actual,error=math.dist(a,actual)))
            self.cmd('Shot filename='+label+' -nosuffix')
        return False
