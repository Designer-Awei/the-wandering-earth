"""Verify local flight axes, coast, roll, camera frame, recoil, stopping and wall response."""
from core import *
from sector import FOE
class Case:
    def __init__(self,r):self.r=r;self.errs=[]
    def prepare(self):self.foe=cl(FOE)
    def enter(self):
        for f in u.GameplayStatics.get_all_actors_of_class(self.r.world,self.foe):f.set_actor_tick_enabled(False)
        self.p=self.r.pawn;self.points={};self.tests={};self.r.doc.update(trace=self.points,assertions=self.tests)
        self.r.drive()
        self.best=0.;self.worst=0.;self.aligned=False;self.falls=[]
        self.past=0.;self.pitch=[];self.axes=[]
        self.r.doc['air']=get(self.p,'InSpace')
    def frame(self,n,t):
        p=self.p;r=self.r
        val=lambda k:get(p,k)
        def test(key,b,obj):
            self.tests[key]=[bool(b),obj]
            if not b:self.errs.append(key)
        raw=xyz(p.get_actor_location());vel=xyz(val('Inertia'))
        camera=r.cam.get_camera_rotation();rotation=p.get_actor_rotation()
        def angles(x):return [round(v,3)for v in [x.pitch,x.yaw,x.roll]]
        def peek(mark):
            self.points[mark]=[round(t,4),[round(i,3)for i in raw],[round(i,3)for i in vel],angles(camera),angles(rotation),val('BumpCount')]
        def at(seconds):return n==round(HZ*seconds)
        if n==3:
            peek('spawn');test('vacuum',val('InSpace')and val('InField')and val('IsAirborne'),val('InSpace'))
        keys=[];fwd=side=x=y=rol=0.;rise=stop=align=False
        s=n/HZ
        if .2<=s<1.2:fwd=1.
        if at(1.2):
            peek('end_accel');self.coast=vel[0]
            test('force',350.<vel[0]<391. and abs(vel[2])<.01,vel)
        if 1.2<=s<2.2:x=90./(.105*HZ)
        if at(2.25):
            peek('turn');test('coast',vel[0]>self.coast*.90 and abs(vel[1])<1.,vel)
            test('look_independent',abs(camera.yaw-90.)<.7 and abs(rotation.yaw-90.)<.7,angles(camera))
        if 2.3<=s<4.1:stop=True
        if at(4.11):
            peek('stopped');test('brake',math.dist(vel,[0]*3)<2.5,vel)
        if at(4.2):keys+=['Pulse','pPulse']
        if at(4.3):
            peek('impulse');test('blue_reaction',-34.<vel[1]<-30. and abs(vel[0])<1.,vel)
        if at(4.5):keys.append('Select')
        if 4.45<=s<5.97:stop=True
        if at(6.):keys+=['Pulse','pPulse']
        if at(6.1):
            peek('amber');test('amber_reaction',-73.<vel[1]<-67. and val('IsIon'),vel)
        if 6.15<=s<7.15:rol=1.
        if 6.3<=s<8.:stop=True
        if at(7.85):
            peek('roll');test('bank',abs(camera.roll)>82. and abs(camera.roll-rotation.roll)<1.,angles(camera))
        if 8.1<=s<8.6:rise=True
        if at(8.64):
            peek('rise_banked');test('local_up',abs(vel[0])>150. and abs(vel[2])<24.,vel)
        if at(8.8):align=True
        if 8.7<=s<10.5:stop=True
        if at(10.4):
            peek('level');test('horizon',abs(camera.pitch)+abs(camera.roll)<1.,angles(camera))
        if 10.55<=s<11.05:rise=True
        if at(11.1):
            peek('up');test('up',vel[2]>160.,vel)
        if 11.2<=s<12.2:keys.append('Low')
        if at(12.25):
            peek('down');test('down',vel[2]<-148.,vel)
        if 12.3<=s<14.45:stop=True
        if at(14.5):
            p.set_actor_location(V(70.,2470.,223.),False,True)
        if 14.51<=s<15.51:keys.append('Run');fwd=1.;side=.34
        if 14.6<s<16.6:self.best=max(self.best,raw[1])
        if val('BumpCount')>0 and not self.aligned:
            self.aligned=True;peek('impact')
            test('reflect_normal',vel[1]<-60.,vel)
            test('retain_tangent',abs(vel[0])>85.,vel)
            test('feedback',val('BumpLevel')>.18,val('BumpLevel'))
        if at(16.6):
            peek('reflected');test('sweep',self.aligned and 2950.<self.best<3000.,self.best)
        if 16.65<=s<17.65:y=194./(.105*HZ)
        if at(17.8):
            peek('inverted')
            a0=xyz(r.cam.get_camera_rotation().get_up_vector());test('pitch_through_pole',a0[2]<-.9,a0)
        if at(17.9):align=True
        if 17.9<=s<19.3:stop=True
        r.drive(' '.join(keys),fwd,side,x,y);r.do(HoldRise=rise,HoldBrake=stop,GoRoll=rol,PressResetRoll=align)
        if at(19.45):
            peek('end');test('second_level',abs(camera.pitch)+abs(camera.roll)<2.,angles(camera))
            r.doc['failures']=self.errs
            assert not self.errs,self.errs
            return True
