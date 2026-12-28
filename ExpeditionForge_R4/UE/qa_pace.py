"""Real UE controller movement at all authored headings. Positions in world centimetres."""
from qa_blend import Case as Base,bones,tf
from core import *
class Case(Base):
    def enter(self):
        self.a=self.r.pawn
        self.mesh=self.a.mesh
        self.r.drive()
        self.bones='root pelvis spine_03 upperarm_l upperarm_r head thigh_l calf_l foot_l thigh_r calf_r foot_r hand_l hand_r foot_ik_l foot_ik_r'.split()
        self.state='TravelCycle PlanarSpeed RunAlpha LowAlpha TravelAlpha DiagonalAlpha LateralAlpha LeftAlpha ReverseAlpha CarryLayer TurnAlpha TurnCycle TurnLeftMix PivotLag AnchorLX AnchorLY AnchorLZ AnchorRX AnchorRY AnchorRZ PlantL PlantR'.split()
        self.plan=[(k,f,s)for k in ['Walk','Run','Low']for f,s in ((1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1),(0,1),(1,1))]
        if ARG.startswith('mix'):
            self.plan=[(k,1,s)for k in ['Walk','Run']for s in [-.26,-.5,-.75,-.90]]
            self.plan+=[('Weave',1,0),('Reverse',1,0),('Turn',0,0),('Snap',0,0)]
    def frame(self,n,t):
        a=self.a;r=self.r
        duration=2.57
        span=round(HZ*duration)
        idx=n//span;phase=float(n%span)/HZ
        if idx>=len(self.plan):
            file=B/'Data/Live'/(TAG+'.json')
            file.write_text(json.dumps(dict(reference={k:self.ready[self.names.index(k)]for k in self.bones},names=self.bones,state=self.state,hz=HZ,plan=self.plan,rows=self.rows),separators=(',',':')),encoding='utf8')
            r.doc.update(trace=str(file),poses=len(self.rows),segments=len(self.plan))
            return True
        k,f,s=self.plan[idx]
        token=n%span
        keys=[]
        dx=0.
        if token==0:keys.append('Reset')
        if n==2:keys.append('View')
        if token==3 and (s or f):dx=-math.degrees(math.atan2(s,f))/get(a,'LookScale')
        if k=='Low' and token>3:keys.append('Low')
        if k=='Run' and token>3:keys.append('Run')
        if k=='Weave':s=math.sin(phase*4.5)
        if k=='Reverse':f=1 if phase<1.16 else -1
        if k=='Turn' and .44<phase<1.54:dx=147./HZ/get(a,'LookScale')
        if k=='Snap' and .66<phase<1.05:dx=-209./HZ/get(a,'LookScale')
        go=.21<phase<2.15
        self.rows.append([idx,phase,xyz(a.get_actor_location()),[get(a,i)for i in self.state],bones(self.mesh,self.bones),get(a,'ThirdPerson'),get(a,'LookHeading')])
        r.drive(' '.join(keys),f if go else 0.,s if go else 0.,dx,0.)
