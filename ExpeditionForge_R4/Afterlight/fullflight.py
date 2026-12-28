"""A native UE rehearsal with the flight controller, the paired aisle and the station encounter.
Instrument only the temporary QA module of the named snapshot. No console writes to the pawn.
"""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Apogee'))
import journey as station
from journey import runqa
EXERCISE="""
        t=n/HZ
        # Pause outside a live return hatch. Reverse after crossing the
        # outer threshold and only then make a clean second approach.
        if 'Aircheck' in TAG and get(self.p,'Checkpoint')==8:
            xy=self.p.get_actor_location()
            if not hasattr(self,'arrived'):self.arrived=t
            if t-self.arrived<2.16:
                self.desired={'F':1}
                assert not get(self.p,'InChamber') and not get(self.p,'Reentered')
            elif xy.x<-3. and not hasattr(self,'first_entry'):
                self.first_entry=t
            if hasattr(self,'first_entry') and t-self.first_entry<1.57:
                forward=self.p.get_actor_forward_vector()
                if xy.x<131. and not getattr(self,'backed',False):
                    self.desired={'W' if forward.x>0. else 'S':1}
                else:
                    self.backed=True
                    self.desired={'F':1}
        # Exercise ordinary EVA zoom in free flight, away from the mounted camera.
        if 'FreeLook' in TAG and get(self.p,'Checkpoint')==7 and get(self.p,'RaidWave')==1 and not get(self.p,'OnBastion'):
            if get(self.p,'BastionNear') and not hasattr(self,'testADS'):self.testADS=t
            if hasattr(self,'testADS') and t-self.testADS<2.46:
                zoom=get(self.p,'Zoom')
                vals=[a for a in self.actors if get(a,'Squadron')==1 and get(a,'Targetable')and not get(a,'Dormant')and get(a,'MarkVisible')]
                self.desired={'RightMouseButton':1,'F':1}
                if vals:
                    a=min(vals,key=lambda obj:get(obj,'WingSlot'))
                    aim=a.get_actor_location()-self.r.cam.get_camera_location()
                    x,y,z=(aim.dot(v)for v in (self.p.get_actor_forward_vector(),self.p.get_actor_right_vector(),self.p.get_actor_up_vector()))
                    gain=.473/max(.01,get(self.p,'LookScale')*(1.-.32*zoom))
                    for key,angle in [('MouseX',math.atan2(y,x)),('MouseY',math.atan2(z,math.hypot(x,y)))]:
                        self.desired[key]=round(max(-87.,min(87.,math.degrees(angle)*gain)),4)
"""
def prepare(tag):
    root,b,e=station.deploy(tag)
    assert 'flight'in runqa.read(root/'freeze.json')
    module=b/'UE/qa_campaign.py'
    target=b/'UE/qa_b4run.py'
    s=module.read_text('utf8')
    # These reads are simultaneous with the controller input record.
    assert s.count('class Input(')==1
    if 'Aircheck' in sys.argv[2]or 'FreeLook' in sys.argv[2]:
        # Insert at the end of Space.select. Only the masked controller keys change.
        s=s.replace('class Input(',EXERCISE+'\nclass Input(')
    s=s.replace('class Input(','''for ch,fields in {
 1:'VoiceCode VoiceAge Odometer HeardSafety',
 2:'HoldAim SightCoupled SightForce SightCount SightLast SightDX SightDY Dings WoundAge ImpactLost ImpactLocated PlayingReel',
 4:'HoldAim SightCoupled SightForce SightCount SightLast SightDX SightDY Dings WoundAge ImpactLost ImpactLocated HandoffAge PassedOuter PassedAft InnerClear OuterClear CaptureAge ThroatRadius InChamber BoardingRequested OnBastion',
 7:'AfterlightBackup AfterlightActive AfterlightRunning AfterlightPosition AfterlightAge'}.items():
    OPTIONS[ch]+=' '+' '.join(k for k in fields.split() if k not in FIELDS+OPTIONS[ch].split())
class Input(''')
    compile(s,str(module),'exec')
    module.write_text(s,'utf8')
    t=target.read_text('utf8')
    a="        if ch==3 or self.frame_in<8 or n%HZ==0 or o.get('JumpQueued'):"
    assert t.count(a)==1
    t=t.replace(a,'''        if ch==4 and o['Rescued']:
            if not hasattr(self,'escort') or not valid(self.escort):
                crew=u.load_class(None,'/Game/Polar/Logic/BP_PS_Rescue.BP_PS_Rescue_C')
                assert crew
                subjects=list(G.get_all_actors_of_class(r.world,crew))
                assert len(subjects)==1
                self.escort=subjects[0]
            row['escort']=dict(pos=probe.vec(get(self.escort,'HabPoint')),
                **campaign.observe(self.escort,'FollowSpan TrailDepth Detours ContactCount Recoveries TowSpeed SweptClear SweptContact'.split()))
'''+a)
    compile(t,str(target),'exec')
    target.write_text(t,'utf8')
    return root,b,e
if __name__=='__main__':
    rev,name=sys.argv[1:3]
    runqa.deploy=prepare
    extra=sys.argv[3:]
    runqa.run(rev,name,30,*extra)
