"""Observe travel, map points, equipment, posture and view modes via stock game input."""
from qa_raw import Case as Input
from core import *
from locations import *
import math
class Case(Input):
    def enter(self):
        super().enter()
        self.site=MAP.split('L_Site')[1]
        self.doc=self.r.doc
    def frame(self,n,t):
        p=self.p;r=self.r;v=lambda k:get(p,k)
        j=n//212;f=n%212
        if j<4:
            airborn=air(self.site,j)
            scenario=[('V',38,39),('RightMouseButton',46,73),('LeftMouseButton',54,62),('V',83,84),
                      ('W',98,130),('LeftShift',105,130),('A',130,143),('F',145,163),
                      ('Home',170,171),('Tab',203,204)]
            keys={k:1 for k,a,b in scenario if a<=f<b}
            self.select(n,keys)
            def check(k,test,actual):self.checks[str(j+1)+'_'+k]=[bool(test),actual]
            a=p.get_actor_location();cam=r.cam.get_camera_location()
            if f in (3,32,69,92,123,161,195):
                observed='SitePoint InSpace ThirdPerson Zoom PlanarSpeed DriftSpeed TotalPulses SiteAge IsAirborne'.split()
                self.doc['state'][n]=dict({k:v(k)for k in observed},loc=xyz(a),cam=xyz(cam),distance=math.dist(xyz(a),xyz(cam)))
            if f in (32,195):
                code='spawn_'if f==32 else 'reset_'
                check(code+'ok',v('InGallery')and v('SiteId')==NAMES.index(self.site)+1 and v('SitePoint')==j,v('SitePoint'))
                check(code+'air',v('InSpace')==airborn,v('InSpace'))
                d=math.dist([a.x,a.y,a.z],POINTS[self.site][j][:3])
                check(code+'dist',d<11.,d)
                check(code+'body',v('ThirdPerson'),v('ThirdPerson'))
                check(code+'camera',math.dist(xyz(a),xyz(cam))>135.,math.dist(xyz(a),xyz(cam)))
            if f==69:
                check('first',not v('ThirdPerson')and v('Zoom')>.93,v('Zoom'))
                check('pulses',v('TotalPulses')>0,v('TotalPulses'))
            if f==123:
                speed=v('DriftSpeed'if airborn else'PlanarSpeed')
                check('move',speed>20,speed)
        else:
            self.select(n,{})
            if f>=12:
                self.checks['cycle']=[v('SitePoint')==0,v('SitePoint')]
                self.doc['failures']=[k for k,(ok,e)in self.checks.items() if not ok]
                return True