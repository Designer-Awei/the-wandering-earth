"""Real-time, offscreen viewport inspection. Input handling delegated to starlane."""
import qa_starlane
from core import *
class Case(qa_starlane.Case):
    def enter(self):
        super().enter();self.trigger={};self.r.doc.update(images=self.trigger)
        u.SystemLibrary.execute_console_command(self.r.world,'DisableAllScreenMessages',self.r.pc)
    def frame(self,n,t):
        pp=self.r.pawn
        k=lambda x:get(pp,x)
        st=k('Checkpoint');wave=k('RaidWave');time0=k('RaidAge')
        flags={
         'Window':st==2,'Airlock':st==5 and k('SealAge')>.54,'Egress':st==6 and k('OuterClear')>.91,
         'Approach':st==7 and wave==0 and k('TimeOutside')>.59,'Flyout':wave==1 and time0>1.29,
         'Clearance':st==6 and k('OuterClear')>.99 and k('StatusAge')>1.396,'Sill':st==7 and k('TimeOutside')<.15,
         'Veer':wave==1 and time0>2.83,'Curve':wave==1 and time0>4.334,
         'Screen':wave==2 and time0>.311,'Arrival':wave==2 and time0>2.195,
         'Broadside':wave==2 and time0>3.59,'Collision':wave==2 and time0>4.256,'Vent':wave==2 and time0>5.063,
         'Cutaway':wave==2 and time0>6.197,
         'Titan':wave==3 and time0>2.215,'Flood':wave==3 and time0>4.927,
         'Shear':wave==4 and k('ShockClock')>.162,'Burst':wave==4 and k('ShockClock')>.774,
         'Sunder':wave==4 and k('ShockClock')>1.27,'Fire':wave==4 and k('ShockClock')>2.09,'Ash':wave==4 and k('ShockClock')>3.12,
         'Wreckage':wave==4 and k('ShockClock')>4.46,'Person':k('EvacClear') and not k('Rescued')and k('RescueRange')<400.,
         'Seal':st==9 and k('SealAge')>.2,
         'Run':wave==1 and time0>5.41,'Mixed':wave==2 and time0>4.51,
         'Heavy':wave==3 and time0>6.07,'Lock':wave==3 and k('ShieldLoss')>=1,'Heart':wave==3 and k('ShieldLoss')==3,
         'Impact':wave==4 and k('ShockClock')>.46,'Rescue':k('EvacClear') and not k('Rescued')and k('RescueRange')<650.,
         'Back':k('Rescued') and k('HandoffAge')>2.,'Hatch':st==8 and k('OuterClear')>.28,'Return':st==11 and k('StatusAge')>1.21}
        for name,yes in flags.items():
            if yes and name not in self.trigger:
                self.trigger[name]=n
                u.SystemLibrary.execute_console_command(self.r.world,'Shot -nosuffix filename=R4_'+ARG+'_'+name+'.png',self.r.pc)
                break
        return super().frame(n,t)

