"""Press the gallery shortcut and verify the live player-camera manager instead of the authored definitions."""
from qa_raw import Case as Input
from core import *
from env_views import load as angles
class Case(Input):
    def enter(self):
        super().enter()
        self.k=MAP.split('L_Site')[1];self.series=angles(self.k)
    def frame(self,n,t):
        p=self.p;r=self.r;v=lambda k:get(p,k)
        seq=[('F4',16),('F2',18),('F2',25)]+[('Tab',16+12*j)for j in range(1,9)]+[('Q',124),('F4',136),('Tab',157)]
        self.select(n,{k:1 for k,m in seq if n==m})
        def test(k,a,b):self.checks[str(n)+k]=[bool(a),b]
        if n==9:self.original=xyz(r.cam.get_camera_location())
        if n in (21,27):test('focus',v('CleanView')==(n==21),v('CleanView'))
        if n in range(23,132,12):
            j=(n-23)//12;j=7 if j==9 else (j%8)
            target=self.series[j]
            position=xyz(r.cam.get_camera_location());r0=r.cam.get_camera_rotation()
            angles=[r0.roll,r0.pitch,r0.yaw]
            fov=r.cam.get_fov_angle()
            err=math.dist(position,target['loc'])
            m=max(abs((a-b+180.)%360.-180.)for a,b in zip(angles,target['rot']))
            r.doc['state'][n]=dict(position=position,angles=angles,fov=fov,name=target['name'])
            test('lens',v('ShowCameras')and v('FrameIndex')==j,v('FrameIndex'))
            test('fov',abs(fov-target['fov'])<.11,[fov,target['fov']])
            test('pos',err<1.,err)
            test('angle',m<.03,m)
        if n==153:
            test('control',not v('ShowCameras')and v('SitePoint')==0,v('SitePoint'))
            gap=math.dist(xyz(r.cam.get_camera_location()),self.original);test('eye',gap<6.,gap)
        if n==179:
            test('room',v('SitePoint')==1,v('SitePoint'))
            r.doc['failures']=[k for k,(ok,e)in self.checks.items() if not ok]
            return True