from core import *
def pos(x):return [round(i,3)for i in xyz(x)]
def vec(r):return [round(x,3)for x in (r.roll,r.pitch,r.yaw)]
class Case:
    def __init__(self,r):self.r=r
    def enter(self):
        p=self.r.pawn
        self.r.doc.update(components={})
        self.r.drive()
        for k in 'Mesh Sleeves Sight Orbit Emitter Pack Cartridge Core Beam Echo'.split():
            c=get(p,k)
            self.r.doc['components'][k]=dict(parent=c.get_attach_parent().get_name(),socket=str(c.get_attach_socket_name()),xyz=pos(c.get_world_location()),visible=c.is_visible(),rotation=vec(c.get_world_rotation()),hidden=get(c,'hidden_in_game'))
        self.r.doc['previous']=propertyset(p,'MaxLux MaxIon Capacity ActiveCharge TotalHits ThirdPerson')
        self.r.doc['rows']=[]
    def frame(self,n,t):
        r=self.r;p=r.pawn
        if n%12==0 or n in (9,13,46,184,290,330,442,510):
            d=dict(n=n,time=t,p=pos(p.get_actor_location()),cam=pos(r.cam.get_camera_location()),aim=vec(r.cam.get_camera_rotation()),fov=round(r.cam.get_fov_angle(),3),
                tool=pos(get(p,'Emitter').get_world_location()),back=pos(get(p,'Pack').get_world_location()),hand=pos(get(p,'Sleeves').get_socket_location('hand_r')),
                tip=pos(get(p,'RayEnd')),charge=get(p,'ActiveCharge'),shot=get(p,'TotalPulses'),hit=get(p,'TotalHits'),v=get(p,'ThirdPerson'),ion=get(p,'IsIon'),air=get(p,'IsAirborne'),low=get(p,'GroundedLow'),reload=get(p,'Reloading'),swap=get(p,'Changing'),
                speed=get(p,'PlanarSpeed'),phase=get(p,'TravelCycle'),adepth=get(p,'Zoom'),following=get(get(p,'Sleeves').get_anim_instance(),'Zoom'))
            r.doc['rows'].append(d)
        items=[]
        if 12<=n<46 or 224<=n<251:items.append('Pulse')
        if 22<=n<51:items.append('Aim')
        for a,b in [(53,'Reload'),(174,'Select'),(252,'View'),(308,'Jump'),(389,'pLow'),(449,'pLow'),(495,'View'),(505,'Reset')]:
            if n==a:items.append(b)
        if 275<=n<365:items.append('Run')
        r.drive(' '.join(items),1. if 255<=n<365 or 400<=n<454 else 0.,1. if 458<=n<=488 else 0.,3. if 446<n<486 else 0.,1.2 if 448<n<490 else 0.)
        return n>=527
