"""Machinery, stock and containers, in the same socket envelopes as the cover."""
from journeyset import *
from math import radians,cos,sin

class Station:
    def __init__(self,key,x,y,w,d,h,r):
        self.key,self.x,self.y,self.width,self.depth,self.height,self.yaw=key,x,y,w,d,h,r
        self.c=cos(radians(r));self.s=sin(radians(r))
    def p(self,x=0.,y=0.,z=0.):
        return self.x+self.c*x-self.s*y,self.y+self.s*x+self.c*y,z
    def base(self,h):
        # The rail skirt has slotted shoes at its ends, matching the floor grates.
        art('Dock',self.p(),self.yaw,(self.width/128.,self.depth/548.,h/119.),self.key+'_Skid')
    def pod(self):
        # Jacketed storage cells from the snow vehicle's three point cradle.
        foot=min(.184*self.height,21.4)
        self.base(foot)
        tpl('ICE','Pod',self.p(z=foot-.5),self.yaw,(self.width/515.,self.depth/503.,(self.height-foot)/291.),
            label=self.key+'_Buffer')
    def hydraulic(self):
        # Nest the moving ram in the slide's forward 1/4 stroke. Both assemblies
        # share the same local origin and port faces, as on the turbine platform.
        py=.151*self.height
        self.base(py)
        size=(self.width/591.,self.depth/359.,(self.height-py)/258.)
        for code,z in [('Caliper',0.),('Slider',68.)]:
            pos=self.p(x=(z-275.)*size[0],z=py-.3)
            tpl('COR',code,pos,self.yaw,size,label=self.key+'_'+code)
    def cradle(self):
        # One grounded inspection drone with its docking shoe. The slot and
        # cable run have the same local coordinates as in the ascent car.
        scale=(self.width/166.,self.depth/328.,self.height/146.)
        tpl('LFT','Cradle',self.p(),self.yaw,scale,label=self.key+'_Shoe')
        tpl('LFT','N6',self.p(y=-23.4*scale[1],z=83.1*scale[2]),self.yaw,scale,label=self.key+'_Inspection')
    def cabinet(self):
        # Door racks enclose a solid upright. A crowned pressure line and
        # inspectable regulators distinguish them from plain stacked pallets.
        w,d,h=self.width,self.depth,self.height
        for k in (-1,1):
            tpl('LFT','TechBay',self.p(x=-k*w*.116),self.yaw+(180. if k>0 else 0.),
                (w/125.,d/778.,(h-20.)/517.),label=self.key+'_Rack')
        for k in (-1,1):
            tpl('ORB','Manifold0' if k<0 else 'Manifold1',self.p(y=k*(d*.5-24.),z=h*.581),self.yaw-k*90.,
                (.63,w/167.,h/226.),label=self.key+'_Pressure')
        art('Conduit',self.p(z=h-21.3),self.yaw+90.,(d/400.,w/140.,.364),self.key+'_Trunk')
    def supplies(self):
        w,d,h=self.width,self.depth,self.height
        art('Lander',self.p(x=.029*w),self.yaw,(w/177.,d/178.,h/132.),self.key+'_Supplies')
    def exchanger(self):
        # Two sealed vertical pressure canisters on a handling pallet. The
        # ventilator caps fit into the pair of insulated vertical pipes.
        w,d,h=self.width,self.depth,self.height
        foot=h*.181
        self.base(foot)
        for k in (-1,1):
            zscale=(h-foot-.5)/157.
            tpl('COR','VentStack',self.p(y=k*d*.239,z=h-15.5*zscale),self.yaw+k*9.,
                (w/186.,d/346.,zscale),label=self.key+'_Duct')
        art('Conduit',self.p(x=-w*.337,z=h*.63),self.yaw+90.,(.0023*d,.402,.23),self.key+'_Line')
def place(key,x,y,w,d,h,r,n):
    bay=Station(key,x,y,w,d,n*h,r)
    if key in ('CentrePallet','BulkPower','ServiceD','Trolley','Unsent'):bay.pod()
    elif key in ('Reserve','OpenKit','SmallTools','ServiceB','RightTools','LatchBox'):bay.hydraulic()
    elif key in ('WheelChock','PressureLink'):bay.cradle()
    elif key in ('InsideCorner','Breakwater','ServiceA','FerryKit','Hydraulics'):bay.cabinet()
    elif key in ('Ports','Transit','ColdStore','MeterCases'):bay.supplies()
    elif key in ('ServiceC','SpareHarness','DockPod','StationPod'):bay.exchanger()
    else:
        # Use the same insulated cases that were unloaded in the opening.
        for level in range(n):
            if level and key not in ('BulkReturn','LiftPallet'):
                art('Lander',(x,y,level*h),r,(w/179.,d/179.,h/132.),key+'_Upper')
            else:
                stock(key+'_%s'%level,x,y,(w/218.,d/243.,h/150.),level*h,r,False)
