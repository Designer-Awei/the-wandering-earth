"""Deliberately controlled line-of-sight test with real geometry and AI. No enemy overrides."""
from core import *
from sector import FOE
class Case:
    def __init__(self,r):
        self.r=r;self.tests={};self.trace=[];self.err=[];self.marks=set()
    def prepare(self):self.enemy=cl(FOE)
    def enter(self):
        self.crew=sorted(u.GameplayStatics.get_all_actors_of_class(self.r.world,self.enemy),key=lambda x:get(x,'Offset'))[:2]
        self.a=self.r.pawn;self.r.doc.update(steps=self.trace,assertions=self.tests)
        self.r.drive()
    def frame(self,n,t):
        a=self.a;v=lambda k:get(a,k)
        def check(k,c,obj):
            self.tests[k]=[bool(c),obj]
            if not c:self.err.append(k)
        def volley():return sum(get(o,'Discharges')for o in self.crew)
        def sight():return sum(int(get(o,'ClearSight'))for o in self.crew)
        def snapshot(k):self.trace.append([k,round(t,2),[round(h,2)for h in xyz(a.get_actor_location())],round(v('Life'),2),sight(),volley(),v('Dings')])
        if n%(HZ//2)==0:snapshot('pulse')
        if t<1.8:self.r.drive('',1.,0.);return
        if 'opened'not in self.marks:
            self.marks.add('opened');self.r.drive('Pulse pPulse')
            check('cart_solid',157.<a.get_actor_location().x<199.,a.get_actor_location().x);return
        if t<8.:self.r.drive('');return
        if 'shelter'not in self.marks:
            snapshot('shelter')
            self.marks.add('shelter')
            check('encounter_active',v('Alerted')and all(get(o,'Alert')for o in self.crew),v('Alerted'))
            check('blocked',sight()==0 and volley()==0,[sight(),volley()])
            check('no_hurt',v('Life')==100. and v('Dings')==0,v('Life'))
            check('blocked_outbound',v('TotalHits')==0 and v('TotalPulses')==1,v('TotalHits'))
        if t<9.32:self.r.drive('',0.,-1.);return
        if t<15.3:
            self.r.drive('')
            if any(get(f,'Focusing')for f in self.crew):self.marks.add('threat')
            return
        snapshot('exposed')
        check('warning','threat'in self.marks,sight())
        check('exposed',volley()>0 and v('Dings')>0 and v('Life')<100.,[volley(),v('Dings'),v('Life')])
        self.r.doc.update(errors=self.err)
        assert not self.err,self.err
        return True
