"""Step the actual camera and body inside a Play-In-Editor session and check freeze stability."""
from core import *
from ps_clips import qxyzw
def tf(v):return xyz(v.translation)+qxyzw(v.rotation)
class Case:
    def __init__(self,r):self.r=r;self.last={};self.errors=[]
    def enter(self):self.a=self.r.pawn;self.r.doc['review']={};self.steps=0;self.drift=0.;self.orbit=0.
    def frame(self,n,t):
        r=self.r;a=self.a
        def v(k):return get(a,k)
        def ask(k,check):
            if not check:self.errors.append(k)
        keys={26:'Reload',52:'View',53:'Photo',97:'Rig',139:'Rig',159:'Photo',255:'Reset',261:'Jump',272:'Photo',311:'Photo',358:'Trial',376:'Photo',401:'Reset'}
        sig=[keys[n]]if n in keys else []
        if 10<=n<22:sig.append('Pulse')
        if 60<n<86:sig.append('Orbit')
        if n in (94,104,114,124,134):sig.append('Select')
        r.drive(' '.join(sig),1. if 33<=n<165 else 0.,0.,31.6 if 61<n<93 else 0.,-1.44 if 61<n<93 else 0.)
        r.do(PressPhoto='Photo'in sig,ZoomIn=n in (94,104,114,124,134))
        if n in (56,76,92,99,119,138,158,164,215,278,305,346,389):
            c=r.cam.get_camera_location();rot=r.cam.get_camera_rotation()
            r.doc['review'][n]=[round(t,3),xyz(a.get_actor_location()),xyz(c),[rot.pitch,rot.yaw],{k:v(k)for k in 'OrbitActive OrbitYaw OrbitDistance FreezePose Reloading ExtractPhase IsAirborne Changing IsIon Zoom'.split()}]
        if n in (58,280):
            self.last=dict(b=[tf(a.mesh.get_socket_transform(str(a.mesh.get_bone_name(i)),u.RelativeTransformSpace.RTS_WORLD))for i in range(a.mesh.get_num_bones())])
            ask('pose_on',v('FreezePose'));ask('context',v('Reloading')if n==58 else v('IsAirborne'))
        if 60<=n<158 or 281<=n<311:
            self.steps+=1
            for i,old in enumerate(self.last['b']):
                now=tf(a.mesh.get_socket_transform(str(a.mesh.get_bone_name(i)),u.RelativeTransformSpace.RTS_WORLD))
                self.drift=max(self.drift,math.dist(now,old))
        if n==145:
            ask('dolly',abs(v('OrbitDistance')-131.)<.01)
            ask('turn',abs(v('OrbitYaw'))>126.)
            ask('not_swapped',not v('IsIon')and not v('Changing'))
        if n==389:ask('trial_lockout',not v('FreezePose')and v('InTrial'))
        if n>=413:
            ask('drift',self.drift<.002)
            r.doc.update(peak=self.drift,bones=self.steps*70,errors=self.errors)
            assert not self.errors,self.errors
            return True
