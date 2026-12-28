"""Gameplay assertions against real collision, body movement and attachment state at several tick rates."""
from core import *
G=u.GameplayStatics
class Case:
    def __init__(self,r):self.r=r;self.events=[];self.failures=[]
    def enter(self):
        self.p=self.r.pawn;self.r.drive()
        self.r.doc['samples']={};self.r.doc['assertions']={};self.r.doc['failure']=self.failures
        self.mode=0;self.n=0;self.time=0.;self.previous=0.
        self.hud=self.r.pc.get_hud()
        assert self.hud.get_class().get_path_name().startswith(HUD+'.')
        self.r.doc['hud']=self.hud.get_class().get_path_name()
        self.turn=False;self.current='Warm';self.next=''
        self.lowin=False;self.out=False;self.lax=0;self.maxZ=0;self.stood=False;self.landed=False;self.jumped=False
        self.automatic=False;self.exercised=False;self.mustScore=False;self.lastG=None
    def check(self,key,ok,details):
        self.r.doc['assertions'][key]=[bool(ok),details]
        if not ok:self.failures.append(key)
    def mark(self,n):
        p=self.p
        self.r.doc['samples'][n]=[round(self.time,3),[round(i,2)for i in xyz(p.get_actor_location())],
            [round(i,2)for i in xyz(self.r.cam.get_camera_location())],
            {k:get(p,k)for k in 'TotalHits TotalPulses ActiveCharge GroundedLow IsAirborne IsIon Reloading Changing ThirdPerson DrawRig IsSlow CleanView'.split()}]
    def begin(self,mode):
        self.mode=mode;self.n=0;self.time=0.
    def startpos(self,y=0.):
        self.p.character_movement.stop_movement_immediately()
        self.p.set_actor_location_and_rotation(V(0.,y,94.),R(),False,True)
    def frame(self,n,t):
        r=self.r;p=self.p
        step=t-self.previous;self.previous=t;self.n+=1;self.time+=step;dt=self.time;now=self.n
        pl=p.get_actor_location()
        def val(k):return get(p,k)
        def check(k,ok,*info):self.check(k,ok,info)
        if self.mode==0:
            if dt>.26:
                self.mark('Spawn')
                check('feet_and_eye',91.<pl.z<97. and 160.<r.cam.get_camera_location().z<169.,pl.z,r.cam.get_camera_location().z)
                check('held',get(p,'Emitter').get_attach_parent()==get(p,'Sleeves')and str(get(p,'Emitter').get_attach_socket_name())=='hand_r'and str(get(p,'Cartridge').get_attach_socket_name())=='hand_l','FP sockets')
                self.startpos(-782.);r.drive('Run',1.);self.begin(1)
        elif self.mode==1:
            r.drive('Run',1.)
            if dt>1.5:
                self.mark('BlockedHurdle')
                check('cannot_walk_through_hurdle',315.<pl.x<348.,pl.x)
                self.startpos(-782.);self.begin(2)
        elif self.mode==2:
            self.maxZ=max(pl.z,self.maxZ)
            if pl.x>213. and not self.jumped:
                r.drive('Run Jump',1.);self.jumped=True;self.mark('JumpStart')
            else:r.drive('Run',1.)
            if val('LandingAge')<.14 and pl.x>410.:self.landed=True
            if dt>=1.84:
                self.mark('ClearedHurdle')
                check('sprint_jump_clear',pl.x>605. and 167.<self.maxZ<185. and self.landed,pl.x,self.maxZ,self.landed)
                r.drive('');self.startpos(782.);self.begin(3)
        elif self.mode==3:
            r.drive('Run',1.)
            if dt>=1.4:
                self.mark('BlockedHigh')
                check('standing_hits_low_portal',329.<pl.x<369.,pl.x)
                self.begin(4)
        elif self.mode==4:
            r.drive('Low' if pl.x<491. else '',1.)
            if pl.x>426. and not self.lowin:
                self.lowin=True;self.mark('EnteredCrouch')
                check('crouch_enter',val('GroundedLow')and pl.z<73. and r.cam.get_camera_location().z<133.,pl.z)
            if 522.<pl.x<632.:
                self.lax+=1
                if not val('GroundedLow'):self.stood=True
            if pl.x>728. and not val('GroundedLow'):self.out=True
            if dt>=4.22:
                self.mark('ExitTunnel')
                check('safe_stand_under_roof',self.lax>5 and not self.stood and self.out and pl.x>735.,self.lax,self.stood,self.out,pl.x)
                r.drive('Reset');self.begin(5)
        elif self.mode==5:
            r.drive('Aim Pulse' if .35<=dt<=5.9 else '')
            if val('Reloading')and not self.automatic:
                self.mark('AutoRefill');self.automatic=True
                check('exhaust',val('ActiveCharge')==0 and val('TotalHits')==val('MaxLux'),val('TotalPulses'),val('TotalHits'))
            if dt>6.35:
                self.mark('AutoReady')
                check('auto_refill',self.automatic and not val('Reloading')and val('ActiveCharge')>0,val('ActiveCharge'))
                check('accuracy',val('TotalHits')>=24 and val('TotalPulses')==val('TotalHits'),val('TotalHits'),val('TotalPulses'))
                r.drive('View Rig Select');self.begin(6)
        elif self.mode==6:
            r.drive('Orbit' if .2<=dt<1.8 else '',dx=760./HZ if .2<=dt<1.8 else 0.)
            if dt>1.52 and not self.turn:
                self.turn=True;self.mark('ThirdOrbit')
                check('inspect_orbit',val('ThirdPerson') and val('DrawRig') and abs(val('OrbitYaw'))>110. and abs(p.get_actor_rotation().yaw)<1.,val('OrbitYaw'),p.get_actor_rotation().yaw)
                check('equip_ion',val('IsIon') and not val('Changing') and val('ActiveCharge')==val('MaxIon'),val('ActiveCharge'))
                check('hidden_views',get(get(p,'Sleeves'),'hidden_in_game') and get(get(p,'Cartridge'),'hidden_in_game') and not get(p.mesh,'hidden_in_game'),True)
            if dt>2.49:
                check('orbit_reset',abs(val('OrbitYaw'))<.2,val('OrbitYaw'))
                r.drive('View Rig Clean Hint Pulse');self.begin(7)
        elif self.mode==7:
            if now==3:
                self.mark('IonSingle')
                check('interface_toggles',not val('DrawRig')and val('CleanView')and val('HintsHidden')and not val('ThirdPerson'),True)
                check('ion_single',val('ActiveCharge')==11,val('ActiveCharge'))
            press={3:'Reload Clean Hint',8:'Lux',14:'pLow'}
            r.drive(press.get(now,''))
            if dt>=3.5:
                check('buffer_swap',not val('IsIon')and val('IonCharge')==12 and not val('Changing') and not val('Reloading'),val('IsIon'),val('IonCharge'))
                r.drive('Reset');self.begin(8)
        elif self.mode==8:
            if now==3:r.drive('Trial')
            else:r.drive('Aim Pulse' if .3<dt<5. else '')
            if 3.<dt<6. and val('InTrial'):self.mustScore=True
            if dt>=30.55:
                self.mark('Report')
                check('trial_full_cycle',self.mustScore and val('HasResult') and not val('InTrial')and val('PreviousResult')==val('PersonalBest') and val('PreviousResult')>=16,val('PreviousResult'),val('PersonalBest'))
                r.drive('Inspect');self.begin(9)
        elif self.mode==9:
            if now==5:
                check('slow_motion',val('IsSlow')and .31<G.get_global_time_dilation(r.world)<.33,G.get_global_time_dilation(r.world))
                r.drive('Reset')
            else:r.drive('')
            if now==14:
                self.mark('Restored')
                check('return_home',abs(pl.x)<.01 and abs(pl.y)<.01 and not val('GroundedLow')and not val('IsSlow') and val('TotalHits')==0 and val('PersonalBest')>0,pl.x,pl.y,val('PersonalBest'))
                assert not self.failures,self.failures
                return True

