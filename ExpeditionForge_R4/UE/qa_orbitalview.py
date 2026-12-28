"""Reproduce orbit input in PIE using an identical native track without touching BP state."""
from qa_raw import Case as Input
from core import *
class Case(Input):
    def enter(self):
        super().enter()
        assert HZ==30
        self.path=[];self.deck=read(B/'QA'/('Track_'+ARG+'.json'))['keys']
        self.r.doc['path']=self.path
    def frame(self,n,t):
        f=n+1
        v=lambda k:get(self.p,k)
        key={k:z for k,a,b,z in self.deck if a<=f<b}
        self.select(n,key)
        fields='ThirdPerson HoldOrbit OrbitActive OrbitHold OrbitAlpha OrbitYaw OrbitTilt LookAngle LookHeading OrbitDistance MouseDX MouseDY Changing IsIon Reloading ExtractPhase CameraClose FreezePose'.split()
        row=dict(n=n,**{k:v(k)for k in fields})
        self.path.append(row)
        if n>=max(z[2]for z in self.deck)+5:
            self.r.doc.update(spins=sum(q['OrbitActive'] for q in self.path),view=max(abs(q['OrbitYaw'])for q in self.path),
                           close=min(q['OrbitDistance']for q in self.path))
            return True