"""Drive enhanced input through the native player controller. No Blueprint property writes."""
from core import *
class Case:
    def __init__(self,r):
        self.r=r;self.keys={};self.events=[];self.peak=0.;self.checks={}
    def enter(self):
        self.p=self.r.pawn
        assert not get(self.p,'UseFrameInput')
        self.r.doc['keys']=self.events;self.r.doc['state']={};self.r.doc['assertions']=self.checks
    def select(self,n,keys):
        for k in set(self.keys)-set(keys):
            self.events.append((n,'release',k))
            u.SystemLibrary.execute_console_command(self.r.world,'Input.-key '+k,self.r.pc)
        for k,val in keys.items():
            if self.keys.get(k)!=val:
                self.events.append((n,'press',k,val))
                u.SystemLibrary.execute_console_command(self.r.world,'Input.+key '+k+' '+str(val),self.r.pc)
        self.keys=keys
    def frame(self,n,t):
        p=self.p;r=self.r
        def val(k):return get(p,k)
        keys={}
        intervals=[('RightMouseButton',10,132),('LeftMouseButton',41,76),('R',90,91),('Two',208,209),('V',271,272),('LeftAlt',289,328),('LeftShift',357,416),('W',350,435),('SpaceBar',388,389),('C',452,453),('C',505,506),('V',512,513),
            ('One',531,532),('Q',605,606),('G',658,659),('Home',701,702),('LeftControl',738,763),('A',769,781),('D',796,813),('S',837,852),
            ('F1',869,870),('F3',883,884),('F2',893,894),('X',913,914),('T',933,934),('T',949,950),
            ('Equals',965,966),('Hyphen',978,979),('Zero',996,997),('MouseScrollDown',1010,1011),
            ('H',1072,1073),('F2',1078,1079),('R',1085,1086),('V',1107,1108),('P',1123,1124),('MouseScrollUp',1157,1158),
            ('P',1183,1184),('MiddleMouseButton',1255,1298),('Home',1320,1321)]
        for k,first,last in intervals:
            if first<=n<last:keys[k]=1
        if 289<=n<328:keys['MouseX']=21.
        if 743<=n<763:keys['MouseY']=3.5
        if 856<=n<865:keys['MouseX']=-5.
        if 1132<=n<1156:keys['MouseX']=27.
        if 1260<=n<1289:keys['MouseX']=-29.
        self.select(n,keys)
        self.peak=max(p.get_actor_location().z,self.peak)
        track='GoForward GoRight MouseDX MouseDY LookHeading LookAngle ThirdPerson OrbitYaw Zoom IsIon TotalHits TotalPulses ActiveCharge PlanarSpeed GroundedLow HintsHidden DrawRig CleanView ShoulderFlip IsSlow LookScale InTrial Reloading'.split()
        def c(k,test,actual):self.checks[k]=[bool(test),actual]
        if n in (8,33,81,127,263,324,388,411,471,527,592,652,684,729,748,778,806,845,875,920,940,972,1003,1064):
            r.doc['state'][n]={k:val(k)for k in track}
        if n==33:c('hold_aim',val('Zoom')>.99,val('Zoom'))
        if n==81:c('hold_fire',val('TotalPulses')==val('TotalHits') and val('TotalHits')>=3,val('TotalHits'))
        if n==127:c('reload',val('Reloading'),val('Reloading'))
        if n==263:c('select_2',val('IsIon')and val('ActiveCharge')==12,val('ActiveCharge'))
        if n==324:c('third_orbit',val('ThirdPerson') and abs(val('OrbitYaw'))>65.,val('OrbitYaw'))
        if n==388:c('forward_run',val('PlanarSpeed')>413.,val('PlanarSpeed'))
        if n==435:c('space',self.peak>165.,self.peak)
        if n==471:c('toggle_low',val('GroundedLow'),val('GroundedLow'))
        if n==527:c('toggle_up',not val('GroundedLow')and not val('ThirdPerson'),val('GroundedLow'))
        if n==592:c('select_1',not val('IsIon'),val('IsIon'))
        if n==652:c('switch_q',val('IsIon'),val('IsIon'))
        if n==684:c('start_trial',val('InTrial'),val('TimeLeft'))
        if n==729:c('home',not val('InTrial')and p.get_actor_location().x<1.,xyz(p.get_actor_location()))
        if n==760:
            c('hold_crouch',val('GroundedLow'),val('GroundedLow'))
            c('mouse_vertical',val('LookAngle')>1.,val('LookAngle'))
        if n==778:c('left',val('GoRight')<0.,val('GoRight'))
        if n==806:c('right',val('GoRight')>0.,val('GoRight'))
        if n==845:c('back',val('GoForward')<0.,val('GoForward'))
        if n==875:
            c('mouse_yaw',val('LookHeading')<-.5,val('LookHeading'))
            c('f1',val('HintsHidden'),val('HintsHidden'))
        if n==920:
            for k in ('CleanView','ShoulderFlip','DrawRig'):c(k,val(k),val(k))
        if n==940:c('slow',val('IsSlow'),val('IsSlow'))
        if n==972:c('faster',val('LookScale')>.11,val('LookScale'))
        if n==1003:c('resetlook',abs(val('LookScale')-.105)<.001,val('LookScale'))
        if n==1064:
            c('wheel',not val('IsIon'),val('IsIon'))
        if n==1117:
            c('full_cell_manual',val('Reloading')and val('ActiveCharge')==val('MaxLux'),val('ExtractPhase'))
            c('hotkeys_clear',not val('HintsHidden')and not val('CleanView'),val('CleanView'))
        if n==1129:self.phase=val('ExtractPhase')
        if n==1173:
            c('stop',val('FreezePose')and val('ThirdPerson') and abs(val('ExtractPhase')-self.phase)<.0001,val('ExtractPhase'))
            c('photo_mouse',val('OrbitYaw')>90,val('OrbitYaw'))
            c('scroll_priority',val('OrbitDistance')<236 and not val('Changing'),val('OrbitDistance'))
        if n==1253:c('resume',not val('Reloading')and not val('FreezePose') and not val('IsIon'),val('ActiveCharge'))
        if n in (1257,1261,1263,1273,1285,1289,1290,1292,1296,1299,1302):
            r.doc.setdefault('orbit_trace',[]).append([n,val('MouseDX'),val('HoldOrbit'),val('OrbitActive'),val('OrbitYaw'),val('LookHeading'),val('OrbitAlpha')])
        if n==1289:c('middle_orbit',val('OrbitActive')and val('OrbitYaw')<-100,val('OrbitYaw'))
        if n==1296:c('middle_still',val('OrbitActive')and val('OrbitYaw')<-100,val('OrbitYaw'))
        if n>=1341:
            c('home_while_third',abs(val('OrbitYaw'))<.01 and val('ThirdPerson'),val('OrbitYaw'))
            errors=[k for k,(ok,e) in self.checks.items() if not ok];r.doc['failures']=errors
            assert not errors,errors
            return True
