"""Human-rate controller envelope built on real key input. This test aims with
imperfect reaction, motion slew and burst duration. It has no special
gameplay permissions. A deterministic stress test, not human playtesting.
"""
import qa_starlane
from core import *
class Case(qa_starlane.Case):
    wave_limit=128.
    journey_limit=340.
    def enter(self):
        super().enter()
        # Maximum turn rate (deg/s), settling delay, tracking error (degrees),
        # burst duration, break, optical zoom, stationary
        self.condition={'Crew':(170.,.34,.88,.81,.186,True,False),
                        'Cadet':(105.,.62,1.49,1.44,.38,False,False),
                        'Pulse':(235.,.188,.444,.321,.157,True,True),
                        'Toggle':(141.,.4,.968,.74,.224,True,False),
                        'Hip':(170.,.32,.737,.83,.244,False,False)}[ARG]
        self.who=None;self.anchor=0.;self.burst=-100.;self.track=False;self.trigger=[]
        self.trial=[]
        self.report.update(controls=self.condition,acquired=self.trigger,observation=self.trial)
    def select(self,n,kc):
        x=self.p
        v=lambda k:get(x,k)
        wave=v('RaidWave')
        t=n/HZ
        if v('Checkpoint')==7 and wave in (1,2,3)and not v('Downed')and self.aimed is not None and x.get_actor_location().x>=1610.:
            foe=self.aimed
            slew,delay,mad,burst,gap,zoom,stationary=self.condition
            if foe!=self.who:
                self.who=foe;self.anchor=t
                self.track=False
                self.trigger.append((n,round(t,2),wave,get(foe,'WingSlot'),v('OfflineCount'),v('Life')))
            spent=t-self.anchor
            if stationary:
                kc={'F':1,**{k:q for k,q in kc.items()if k.startswith('Mouse')}}
            if ARG=='Toggle' and n%193==89:kc['V']=1
            kc.pop('LeftMouseButton',None)
            if spent<delay*.71:
                for axis in ('MouseX','MouseY'):kc.pop(axis,None)
            else:
                gain=.473/max(.01,v('LookScale')*(1.-.32*v('Zoom')))
                # Degrees turned by the native mouse axis in one update.
                # Give the player time to reach full tracking speed.
                yaw=kc.get('MouseX',0.)/gain
                pitch=kc.get('MouseY',0.)/gain
                delta=math.hypot(yaw,pitch)
                cap=slew/HZ*min(1.,(spent-delay*.71)*8.)
                factor=min(.71,cap/max(.001,delta))
                for key,orig,phase in [('MouseX',yaw,2.187),('MouseY',pitch,.353)]:
                    noise=mad*(.814*math.cos(5.16*t+phase)+.386*math.sin(12.41*t-1.84*phase)+.17*math.cos(21.23*t+phase))
                    a=max(-cap,min(cap,(orig+noise)*factor))
                    if abs(a)>.042:kc[key]=round(a*gain,4)
                    else:kc.pop(key,None)
                if zoom and delta<16. and not v('Reloading'):kc['RightMouseButton']=1
                if spent>delay and delta<4.45 and t>self.burst+burst+gap:
                    self.burst=t;self.track=True
                if self.track and t<self.burst+burst and not v('Reloading'):kc['LeftMouseButton']=1
            if n%max(1,HZ//6)==0:
                self.trial.append((n,wave,get(foe,'WingSlot'),v('Zoom'),round(v('Life'),1),
                    v('TotalPulses'),v('TotalHits'),v('Dings'),v('OfflineCount'),v('ShieldLoss'),v('ActiveCharge')))
        return super().select(n,kc)

