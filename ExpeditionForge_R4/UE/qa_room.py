"""Follow the camera when backed against the rear bulkhead or passing the low bridge."""
from core import *
class Case:
    def __init__(self,r):
        self.r=r
    def enter(self):
        self.p=self.r.pawn;self.r.drive()
        self.record=[];self.r.doc['path']=self.record
        self.worst={};self.crowded={};self.back=0;self.overlap={}
    def frame(self,n,t):
        r=self.r;a=self.p
        z=a.get_actor_location()
        v=lambda k:get(a,k)
        cam=r.cam.get_camera_location()
        def place(x,y):
            a.character_movement.stop_movement_immediately()
            a.set_actor_location_and_rotation(V(x,y,94.),R(),False,True)
        block='rear' if n<233 else 'passage' if n<527 else 'port' if n<722 else 'return'
        if n==2:r.drive('View')
        elif n<231:r.drive('',-1. if n<196 else 0.)
        elif n==231:r.drive('Reset')
        elif n==233:place(255.,782.);r.drive('Low',1.)
        elif n<527:r.drive('Low' if z.x<575 else '',1.)
        elif n==527:r.drive('Reset')
        elif n==532:place(550.,931.);r.drive('Low')
        elif n<536:r.drive('Low')
        elif n<722:r.drive('Low Orbit',0.,0.,13.85,1.4 if n<618 else -1.52)
        elif n==722:r.drive('Reset')
        else:r.drive('')
        if n==194:self.back=z.x
        if n==524:self.exit=z.x
        if n>=7 and n not in range(230,245)and n not in range(526,544)and n not in range(719,738):
            loc=xyz(z);eye=xyz(cam)
            horiz=math.dist(loc[:2],eye[:2])
            head=a.mesh.get_socket_location('head')
            d=math.dist(xyz(head),eye)
            hidden=get(a.mesh,'hidden_in_game')
            hand=not get(v('Sleeves'),'hidden_in_game')
            if not hidden:
                self.worst[block]=min(self.worst.get(block,999.),d)
                if d<39. or (horiz<44. and z.z-52.<cam.z<z.z+123.):self.crowded[block]=self.crowded.get(block,0)+1
            if hidden==hand==True:self.overlap[block]=self.overlap.get(block,0)+1
            if n%6==0:self.record.append([block,n,*[round(val,2)for val in loc+eye+[d,horiz]],hidden,hand,v('GroundedLow')])
        if n>=748:
            r.doc.update(minimum=self.worst,invaded=self.crowded,fallback=self.overlap,back=self.back,exit=self.exit)
            assert self.back<-410. and self.exit>721.,(self.back,self.exit)
            assert not get(a.mesh,'hidden_in_game') and get(v('Sleeves'),'hidden_in_game')
            return True

