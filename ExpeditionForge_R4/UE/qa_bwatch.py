"""Play as a first-time visitor on suit jets, looking past the two teams
before taking the battery. Disabled in production. Uses standard controller keys."""
import qa_bastion
from qa_bastion import *
class Case(qa_bastion.Case):
    def operate(self,n,t,kc):
        p=self.p;v=lambda name:get(p,name)
        age=v('TimeOutside')
        if not v('BastionVisits') and not v('OnBastion') and age<6.96:
            here=p.get_actor_location()
            goal=(746.,-93.,390.)if here.x<435. and here.z<347. else(930.,-409.,1337.)
            self.fly(kc,goal)
            if here.z>468.:
                guide=(1910.,791.,1027.) if age<3.29 else ((2783.,476.,1172.) if age<4.28 else (5782.,-358.,630.))
                axis=V(*guide)-self.r.cam.get_camera_location()
                x,y,z=[axis.dot(d)for d in (p.get_actor_forward_vector(),p.get_actor_right_vector(),p.get_actor_up_vector())]
                for key,a in [('MouseX',math.degrees(math.atan2(y,x))),('MouseY',math.degrees(math.atan2(z,math.hypot(x,y))))]:
                    kc.pop(key,None)
                    if abs(a)>.018:
                        gain=max(.01,v('LookScale')*(1.-.32*v('Zoom')))
                        kc[key]=round(max(-55.,min(55.,a*.386/gain)),4)
                if 5.62<age<6.73:kc['RightMouseButton']=1
            return True
        return super().operate(n,t,kc)
    def capture(self,n,t):
        x=get(self.p,'TimeOutside')
        for i,sec in enumerate((1.05,1.56,2.02,2.49,2.94,3.27,3.68,3.98,4.31,4.65,4.91,5.21,5.6,5.89,6.14,6.45,6.73,7.0,7.4,7.8,8.26)):
            k='Survey%02d'%i
            if sec<=x<sec+.075 and k not in self.images:
                self.images[k]=n;self.exec0('Shot -nosuffix filename=BS_'+ARG+'_'+k+'.png');return
        super().capture(n,t)
