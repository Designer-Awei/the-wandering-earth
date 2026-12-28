"""Local, instantaneous editor checks for asset endpoints. No runtime tick or input.
Do not save a temporary measurement state as the team's map.
"""
from ue_levels import *
class Endpoints:
    def __init__(self,name):
        self.name=name
        self.byname={a.get_actor_label():a for a in A.get_all_level_actors()}
        self.mats={};self.base={}
        for name,a in self.byname.items():
            if a.root_component is None:continue
            c=a.root_component
            p=c.get_editor_property('relative_location')
            q=c.get_editor_property('relative_rotation')
            self.base[name]=((p.x*.01,-p.y*.01,p.z*.01),(q.pitch,q.yaw,q.roll))
    def move(self,name,pt=None,angles=None,offset=ZERO,turn=ZERO):
        p,q=self.base[name]
        v=[l+r for l,r in zip(pt if pt is not None else p,offset)]
        a,b,c=[l+r for l,r in zip(angles if angles is not None else q,turn)]
        root=self.byname[name].root_component
        root.set_relative_location(vec(v),False,True)
        root.set_relative_rotation(ROTS(pitch=a,yaw=b,roll=c),False,True)
    def material(self,key,**values):
        if key not in self.mats:
            items=[]
            for a in self.byname.values():
                if not isinstance(a,u.StaticMeshActor):continue
                c=a.static_mesh_component
                for idx,mat in enumerate(c.get_materials()):
                    if mat and mat.get_name()=='MI_'+key:
                        inst=c.create_dynamic_material_instance(idx,mat)
                        if not inst:raise RuntimeError('Cannot instance '+key)
                        items.append(inst)
            if not items:raise KeyError('No MI_'+key)
            self.mats[key]=items
        for mat in self.mats[key]:
            for name,value in values.items():
                mat.set_scalar_parameter_value(name,float(value))
                if abs(mat.get_scalar_parameter_value(name)-value)>.0001:
                    raise ValueError('Unbound material field '+key+'.'+name)
    def lamp(self,name,energy):
        c=self.byname[name].get_component_by_class(u.PointLightComponent)
        c.set_intensity(float(energy))
    def cor(self,state):
        # Discrete test vectors, independently adjustable by GAME.
        table={'Cold':(0.,0.,0.,-18.,0.,1.),'Early':(.487,.159,.548,27.,.51,1.4),
            'Hold':(.746,.217,.817,32.,1.,1.93),'Release':(.812,.189,.863,-18.,.79,2.341),
            'Balanced':(1.,0.,1.,-18.,.12,3.46),'Wind':(1.,0.,1.,-18.,.12,5.14),
            'Excess':(1.081,.109,1.36,-18.,.0,6.41)}
        brake,coast,phase,lever,load,clock=table[state]
        self.material('TrimBand',Brake=brake,Coast=coast)
        if 'COR_Jet' in self.byname:
            for key in ('PolarFire','PolarHalo','PolarStorm','ReturnCorona','ReturnJet','DeckMist'):
                self.material(key,Load=load,CaptureTime=clock)
        self.material('Horizon',Phase=phase,CaptureTime=clock)
        self.move('Handle',angles=(lever,0,0))
        self.move('Release',offset=(0,0,-.016 if load>.9 else 0.))
        for i,key in enumerate(('Base','Middle','Upper')):
            open_=state!='Cold' and (state!='Early' or i==0)
            for j in (0,3,6,9,11,13,15,18,21):
                self.move(f'{key}_{j:02d}_Ram',offset=(1.54 if open_ else 0.,0.,0.))
            self.move(key+'Rotor',angles=(0.,(clock-.71)*(13.24+i*3.179)*(-1 if i==1 else 1) if open_ else 0.,0.))
            if key+'Filament' in self.byname:
                self.material(key+'Current',Load=load if open_ else .0,Bypass=max(0.,1.-load) if open_ else 0.,CaptureTime=clock)
        u.log('TWE_VECTOR '+str((state,brake,coast,phase,lever)))
    def orb(self,state):
        outreach={'Closed':0.,'Crack':.317,'Push':.686,'Open':1.,'Panel':1.}[state]
        for sign,key in ((1,'Shutter_L'),(-1,'Shutter_R')):
            self.move(key,pt=(.068,sign*(.81+1.443*outreach),1.77))
        self.move('Spin_Habitat',turn=(0.,19.6 if state=='Panel' else 0.,0.))
        self.move('Spin_Collector',turn=(0.,-21.4 if state=='Panel' else 0.,0.))
    def lft(self,state):
        height={'Port':.032,'Release':.094,'Cloud':.161,'Mist':.238,'Upper':.376,'Blue':.572,'Catch':.741,'Dock':.846,'Night':1.}[state]
        secure=state in ('Port','Release','Cloud','Mist','Upper','Dock','Night')
        alarm=0. if secure or height<.422 else 1.
        from motion import ring, altitude, drift, smooth
        rise=altitude(height)
        import lift_path
        phase=lift_path.inverse(height)
        for sign,side in ((1,'L'),(-1,'R')):
            self.move('FeedHead_'+side,offset=(0.,sign*lift_path.retract(phase,sign),0.))
        x,y,z,rx,ry,rz=ring(smooth((height-.421)/.151)*(1.-smooth((height-.741)/.105)))
        self.move('Washer',pt=(x,y,z),angles=(-ry,-rz,rx))
        self.move('District',offset=(0.,0.,-rise))
        self.move('HighClamps',offset=(0.,0.,-lift_path.optical(phase)))
        self.move('Link_SpinKeel',pt=lift_path.crossing(phase))
        self.move('Link_Spin_Habitat',turn=(0.,phase*2.164,0.))
        self.move('Link_Spin_Collector',turn=(0.,-phase*.712,0.))
        self.move('CounterCar',pt=lift_path.downline(phase))
        self.move('Hauler',pt=(*self.base['Hauler'][0][:2],lift_path.convoy(phase)))
        # The flyer ascends on a separate course. GAME owns the timebase.
        travel=drift(height)
        self.move('Surveyor',offset=(.325*travel,-.107*travel,travel))
        self.material('Condensate',Wake=max(0.,min(1.,1.63-height*4.19)))
        self.material('Streamers',Wake=max(0.,min(1.,1.63-height*4.19)))
        self.material('Porthole',Height=height)
        for key in ('Stratos','Stratum'):self.material(key,Height=height,CaptureTime=3.141)
        self.material('VeilCloud',Opacity=.183*max(0.,1.-height*1.436))
        self.material('Diagnostic',Secured=float(secure))
        self.material('Repeater',Height=height,Fault=alarm,Secured=float(secure))
        self.material('RailLamp',Secured=float(height>.04))
        for key in ('Fault','Embers'):self.material(key,Alarm=alarm,CaptureTime=3.141)
        for s in (-1,1):
            self.move(f'Shoe_{s}',offset=(0,.144*s*(1.-secure),0.))
            self.lamp('Hazard_'+str(s),33.*alarm)
            if s==1:
                for j in (-5,0,5):self.move(f'Mag_1_{j}',offset=(0.,0.,lift_path.guide_shift(phase,j)))
            for j in (0,1):self.move(f'Lock_{s}_{j}',offset=(0,-.591*s*(height>.04),0))
        mu=max(0.,min(1.,(height-.074)/.524))
        ease=mu*mu*(3.-2.*mu)
        self.move('Key_LFT',angles=(-6.62+ease*(-1.84+height*8.6),-177.13+ease*17.,0.))
        sun=self.byname['Key_LFT'].get_component_by_class(u.DirectionalLightComponent)
        sun.set_intensity(4.719+ease*1.461)
        sun.set_light_color(color((1.,.649+ease*.273,.331+ease*.52)))
        self.lamp('Threshold',111.-57.*ease)
        self.lamp('LockIndicator',12.21*alarm)
        self.move('N6',pt=(1.451,-1.417,.831) if secure else (1.451,-1.183,2.39),angles=(0.,0.,0.) if secure else None)
        self.move('Plug',angles=(0.,0.,37.6) if secure else (0.,0.,0.))
    def ice(self,state):
        from layout_contact import course,distance,prints
        from layout_fleet import raise_bed
        from quarry import TILT
        raise_bed(self,{'Tipped':TILT,'Load':TILT*.5,'Park':TILT*.19,'Bay':TILT*.31}.get(state,0.))
        values={'Frost':(0.,0.,0.,0.,0.),'Sweep':(0.,.39,.39,0.,0.),
                'Clear':(0.,.973,.973,0.,0.),'Idle':(0.,0.,1.,0.,0.),
                'Turn':(13.6,.0,1.,7.41,.27),'Crab':(22.5,.0,1.,9.81,.32),
                'Approach':(36.8,.0,1.,8.56,.14),'Gate':(51.21,.0,1.,7.63,.036),
                'Through':(62.7,.0,1.,6.79,.017),'Cross':(70.45,.0,1.,7.20,.017),'Passed':(75.36,.0,1.,8.41,.022),
                'Tipped':(0.,0.,1.,0.,0.),'Load':(0.,0.,1.,0.,0.),'Bay':(100.5,.0,1.,.0,.0),
                'Park':(110.71,.0,1.,0.,0.)}
        x,stroke,clean,v,skid=values[state]
        y,steer=course(x)
        roll=-degrees(distance(x)/1.34)
        self.move('Backbone',pt=(x,y,0.))
        if 'Console' in self.byname and 'RearDisplay' in self.byname:
            self.material('HaulCab',SpeedKph=v*3.6,RearDistance=max(.0,70.45-x),
                          **{f'Steer{i:02d}':-degrees(steer) for i in range(1,7)})
        self.material('Hoarfrost',Stroke=stroke,Wiped=clean)
        self.move('Yoke',turn=(0.,0.,-3.42*degrees(steer)))
        self.material('WheelMist',Speed=v,Slip=skid,Water=.651 if x>46. else .23,CaptureTime=2.098+x*.062)
        for sign,side in [(1,'L'),(-1,'R')]:
            self.move('Wiper_'+side,turn=(0.,0.,sign*88.*stroke))
            for axle in range(1,7):
                tail=f'{axle:02d}_{side}'
                self.move('Steer_'+tail,turn=(0.,-degrees(steer),0.))
                self.move('Roll_'+tail,turn=(roll,0.,0.))
        prints(self.byname['ICE_TrackHistory'],x)
        u.log('TWE_CRAB '+str([x,y,degrees(steer),roll,v]))
    def show(self,state):
        getattr(self,self.name.lower())(state)
        u.log('TWE_ENDPOINT '+self.name+' '+state)
