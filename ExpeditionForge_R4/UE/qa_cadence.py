"""Native input replay including press/release edges, ADS, camera change, swap and rest."""
import qa_raw
from core import *
class Case(qa_raw.Case):
    def enter(self):
        super().enter()
        self.events0=[];self.trace=[];self.last=0;self.kt=[];self.pulses=[];self.mask=False;self.spark=False
        self.r.doc.update(impulses=self.events0,trace=self.trace)
    def frame(self,n,t):
        p=self.p;r=self.r
        def v(k):return get(p,k)
        def c(k,test,x):self.checks[k]=[bool(test),x]
        f=n/HZ
        key={}
        for k,a,b in [('LeftMouseButton',.4,1.9),('RightMouseButton',1.,2.10),('V',2.20,2.23),('LeftMouseButton',2.45,2.49),
             ('LeftMouseButton',2.70,3.20),('D',2.62,3.09),('Two',3.65,3.70),('LeftMouseButton',4.80,5.94),('RightMouseButton',4.98,5.81),
             ('LeftMouseButton',6.23,6.27),('V',6.55,6.6)]:
            if int(round(a*HZ))<=n<max(int(round(b*HZ)),int(round(a*HZ))+1): key[k]=1
        self.select(n,key)
        number=v('TotalPulses')
        if number!=self.last:
            self.events0.append(dict(f=n,t=round(f,5),pulse=number,series=v('SeriesCount'),ion=v('IsIon'),left=v('ActiveCharge'),surface=v('SurfaceFound'),point=xyz(v('RayEnd')),tp=v('ThirdPerson'),zoom=v('Zoom'),hold=v('HoldPulse'),pressed=v('PressPulse'),queue=v('FireBuffer')))
            self.last=number
        self.mask=self.mask or any(not get(v(k),'hidden_in_game') for k in ['Echo','Beam'])
        self.spark=self.spark or any(not get(v(k),'hidden_in_game') for k in ['ChipA','ChipB','ChipC'])
        self.kt.append(v('StrikeLift'))
        if n>=0:self.trace.append([n,number,round(v('StrikeLift'),4),round(v('StrikeRate'),4),round(v('HeatLevel'),4),round(v('CarrierGain'),4),int(v('HoldPulse')),round(v('RepeatWait'),6),int(v('SurfaceFound')),int(v('FXEnabled')),int(v('PressPulse')),round(v('FireBuffer'),4)])
        if n==round(2.13*HZ):
            c('release_stops_cadence',number==15 and not v('IsRepeating') and v('CarrierGain')<.012,[number,v('CarrierGain')])
        if n>=round(7.14*HZ):
            a0=[x for x in self.events0 if x['t']<2.12]
            a1=[x for x in self.events0 if 2.32<x['t']<2.68]
            a2=[x for x in self.events0 if 2.68<=x['t']<3.45]
            b0=[x for x in self.events0 if 4.8<=x['t']<6.06]
            b1=[x for x in self.events0 if x['t']>=6.13]
            def check(name,group,count,rate,mini):
                c(name+'_count',len(group)==count and all(x['ion']==mini and (x['hold'] or (count==1 and x['pressed'])) for x in group),len(group))
                error=max([abs((x['f']-group[0]['f'])/HZ-rate*i)for i,x in enumerate(group)]or[9.])
                c(name+'_timing',error<1./HZ+.0001,error)
                c(name+'_sequence',[x['series']for x in group]==list(range(1,count+1)),[x['series']for x in group])
            check('hold',a0,15,.1,False);check('tap',a1,1,.1,False);check('lateral',a2,5,.1,False)
            check('short',b0,8,.15,True);check('short_tap',b1,1,.15,True)
            c('no_ghost',number==30,number)
            c('perspective',a0 and a2 and a0[0]['tp']!=a2[0]['tp'],v('ThirdPerson'))
            c('pose_keeps_moving',max(self.kt)>.67 and max(self.kt)<1.35,max(self.kt))
            c('spring_settled',max(self.kt[-int(HZ*.22):])<.005,v('StrikeLift'))
            c('no_beam',not self.mask,self.mask)
            anyhit=any(x['surface']for x in self.events0)
            c('fx_coherent',self.spark==anyhit,[self.spark,anyhit])
            c('no_lingering_fx',not v('FXEnabled')and all(get(v(k),'hidden_in_game')for k in ['ChipA','ChipB','ChipC','DustA','DustB','DustC','HandBlink','BodyBlink','BodyMist','HandMist']),v('FXEnabled'))
            c('carrier_muted',v('CarrierGain')<.001 and not v('IsRepeating'),v('CarrierGain'))
            c('ammo',v('LuxCharge')==3 and v('IonCharge')==3,[v('LuxCharge'),v('IonCharge')])
            errors=[k for k,(ok,e) in self.checks.items() if not ok];r.doc['failures']=errors
            assert not errors,errors
            return True