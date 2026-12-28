"""Native key regression for the ION choreography in the two team environments."""
from core import *
from qa_raw import Case as Input
from qa_blend import tf
class Case(Input):
    def enter(self):
        super().enter()
        self.ob=[];self.r.doc['path']=self.ob
    def frame(self,n,t):
        p=self.p;r=self.r;v=lambda k:get(p,k)
        free=ARG.startswith('free')
        walled=ARG.startswith('portal')
        delay=1.65 if free else 0.
        def hit(a,b):return round((a+delay)*HZ)<=n<max(round((b+delay)*HZ),round((a+delay)*HZ)+1)
        spans=[('Two',.24,.30),('V',1.17,1.23),('LeftMouseButton',1.43,1.84),('RightMouseButton',1.35,2.38),
               ('R',2.,2.055),('D',2.26,3.2),('LeftControl',2.44,3.32),('V',3.03,3.08),
               ('LeftMouseButton',4.2,6.02),('V',6.64,6.70),('R',6.85,6.90),('A',6.40,7.38),('One',7.41,7.49),
               ('V',9.,9.075),('LeftMouseButton',9.18,9.24),('R',9.49,9.55)]
        raw={k:1 for k,a,b in spans if hit(a,b)}
        if free and n in [round(h*HZ)for h in (.35,.73,1.12)]:raw['Tab']=1
        self.select(n,raw)
        def part(k):return tf(v(k).get_world_transform())
        def shown(k):return not get(v(k),'hidden_in_game')
        full=v('ThirdPerson')and not v('CameraClose')
        a=dict(n=n,fn=n/HZ,ion=v('IsIon'),tp=full,requested=v('ThirdPerson'),close=v('CameraClose'),site=v('SitePoint'),pos=xyz(p.get_actor_location()),change=v('Changing'),cycle=v('Reloading'),amount=v('ActiveCharge'),
                pressed=v('PressReload'),pulses=v('TotalPulses'),phase=v('ExtractPhase'),blend=v('Exchange'),
                visible=[shown(k)for k in ('Pack','Core','Emitter','Cartridge')],low=v('GroundedLow'),air=v('InSpace'),
                lateral=v('DriftSpeed' if v('InSpace') else 'PlanarSpeed'))
        if a['cycle']and a['ion']:
            a['body']=dict(glow=part('Pack'),cell=part('Core'))
            a['fp']=dict(glow=part('Emitter'),cell=part('Cartridge'))
        self.ob.append(a)
        if n<round((11.88+delay)*HZ):return
        def chk(k,yes,x):self.checks[k]=[bool(yes),x]
        live=[x for x in self.ob if x['fn']>.15+delay]
        changes=[x for i,x in enumerate(live) if i and x['ion']!=live[i-1]['ion']]
        chk('two_switches',len(changes)==2 and changes[0]['ion'] and not changes[-1]['ion'],[x['fn']for x in changes])
        intent=[q for i,q in enumerate(live) if i and q['requested']!=live[i-1]['requested']]
        chk('all_four_view_presses',len(intent)==4,[q['fn']for q in intent])
        chk('requested_camera_consistency',all(q['tp']==(q['requested']and not q['close'])for q in live),sum(q['close']for q in live))
        if free:chk('open_orbit',all(x['site']==3 for x in live),[live[0]['site'],live[-1]['site']])
        if walled:
            chk('auto_occlusion',any(x['close']and x['requested']for x in live),sum(x['close']for x in live))
            chk('back_in_third',live[-1]['tp'],live[-1]['tp'])
        wrong=[x['n']for x in live if x['visible']!=[x['tp']]*2+[not x['tp']]*2]
        chk('attached_in_selected_view',not wrong,wrong[:15])
        chk('single_transition',not any(x['change'] and x['cycle']for x in live),len(live))
        active=[]
        for x in live:
            if not x['cycle']:continue
            if not active or x['n']!=active[-1][-1]['n']+1:active.append([])
            active[-1].append(x)
        chk('cycles',len(active)==3,[(x[0]['fn'],x[-1]['fn'])for x in active])
        for j,arr in enumerate(active):
            prefix='pass_'+str(j)+'_'
            chk(prefix+'duration',abs(len(arr)/HZ-1.7)<1.1/HZ,len(arr)/HZ)
            chk(prefix+'model',all(x['ion']==(j<2) for x in arr),int(arr[0]['ion']))
            chk(prefix+'monotone',all(y['phase']>x['phase'] for x,y in zip(arr,arr[1:])),arr[-1]['phase'])
            chk(prefix+'no_secondary_pulse',len(set(x['pulses']for x in arr))==1,arr[-1]['pulses'])
            if j==1:chk('auto_empty',arr[0]['amount']==0,arr[0]['amount'])
            cap=12 if j<2 else 24
            fullphase=next((x['phase']for x in arr if x['amount']==cap),-1.)
            chk(prefix+'commit',abs(fullphase-(.677 if j<2 else .761))<1.1/(1.7*HZ),fullphase)
            if j<2:
                chk(prefix+'toggle_while_active',len(set(x['requested']for x in arr))==2,[arr[0]['requested'],arr[-1]['requested']])
                if not walled:chk(prefix+'both_views',len(set(x['tp']for x in arr))==2,[arr[0]['tp'],arr[-1]['tp']])
                else:chk(prefix+'close_clearance',all(q['close'] or q['tp']==q['requested']for q in arr),sum(q['close']for q in arr))
                chk(prefix+'moving',max(x['lateral']for x in arr)>21.,max(x['lateral']for x in arr))
                chk(prefix+'weight',all(x['blend']>.999 for x in arr if .51<=x['phase']<=.71),min(x['blend']for x in arr if .51<=x['phase']<=.71))
        chk('posture',any(x['air']or x['low'] for x in active[0]),active[0][0]['air'])
        chk('idle_end',not v('Reloading')and not v('Changing')and not v('IsIon')and v('ActiveCharge')==24,v('ActiveCharge'))
        failures=[k for k,(ok,d)in self.checks.items()if not ok];r.doc['failures']=failures
        assert not failures,failures
        return True