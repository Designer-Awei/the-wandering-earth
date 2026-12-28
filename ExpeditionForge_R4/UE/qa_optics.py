"""Sample the in-game first-person viewport and attachment independently at the end of each game frame."""
from qa_raw import Case as Input
from qa_blend import tf
from core import *
class Case(Input):
    def enter(self):
        super().enter()
        self.sample=[];self.r.doc['optics']=self.sample
        self.fields='TotalPulses SeriesCount IsIon Zoom PlanarSpeed RunAlpha StrikeLift StrikeSwing HeatLevel LookLagX LookLagY BraceLean EyeFov Pulse KickPhase ShoulderSway'.split()
        self.r.doc['fields']=self.fields
    def frame(self,n,t):
        p=self.p;r=self.r;v=lambda k:get(p,k)
        # No camera shakes, console nudges or artificial aim input during the held pulses.
        spans=[('RightMouseButton',1.1,3.98),('LeftMouseButton',2.,3.52),('LeftMouseButton',4.64,5.31),
            ('R',5.64,5.70),('W',7.73,12.15),('LeftShift',9.24,10.74),('RightMouseButton',10.85,12.72),
            ('D',11.11,11.55),('A',11.65,12.05),('MouseX',11.12,11.35),('MouseX',11.73,11.94),
            ('Two',13.05,13.09),('RightMouseButton',14.38,16.84),('LeftMouseButton',15.14,16.31)]
        key={k:(53./HZ/.105*(1 if a<11.6 else -1) if k=='MouseX'else 1)for k,a,b in spans if round(HZ*a)<=n<round(HZ*b)}
        self.select(n,key)
        rot=r.cam.get_camera_rotation()
        if n>10:assert not v('ThirdPerson')
        self.sample.append([n,tf(v('Sight').get_world_transform()),tf(v('Emitter').get_world_transform()),
            xyz(r.cam.get_camera_location())+[rot.roll,rot.pitch,rot.yaw],r.cam.get_fov_angle(),[v(k)for k in self.fields]])
        if n>=round(17.42*HZ):
            self.checks.update(fp=[not v('ThirdPerson'),v('ThirdPerson')],swapped=[v('IsIon'),v('IsIon')],held=[v('TotalPulses')>=30,v('TotalPulses')])
            assert all(ok for ok,x in self.checks.values())
            return True