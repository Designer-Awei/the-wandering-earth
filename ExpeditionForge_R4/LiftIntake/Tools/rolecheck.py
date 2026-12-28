"""Read-only SH/07A checks from the *integrated* Blueprint, after each UE world tick.
The geometry test in RigLab separately checks dense triangle pairs on the passenger rig.
"""
from elevlib import *
import re
SLOTS='SH07Body SH07Interior SH07Helmet SH07Harness'.split()
PROXIES='SuitFlightSuit SuitGloveL SuitGloveR SuitArmL SuitArmR PressureCoat Helmet07A'.split()
WATCH='pelvis hand_l hand_r foot_l foot_r'.split()
MORPH=['CabinLap','CabinTilt','CabinBrace']
class Rider:
    def __init__(self,trip):
        self.trip=trip;self.p=trip.p;self.s=trip.data['Rider']={}
        self.components=[get(self.p,k)for k in SLOTS]
        self.a,self.i=self.components[:2]
        self.proxies=[get(self.p,k)for k in PROXIES]
        self.bones=[str(self.a.get_bone_name(i))for i in range(self.a.get_num_bones())]
        self.views=[None,get(self.p,'ViewTrailing'),get(self.p,'ViewUnderslung'),get(self.p,'ViewDownrange')]
        self.details=[]
        self.digits=[item for item in self.bones if re.fullmatch(r'(pinky|little|middle|thumb|index|ring)_0[123]_[lr]',item)]
        self.s.update(steps={},ticks=0,waiting=0,swaps=0,fingers=self.digits,count=len(self.bones),errors=[],samples=self.details,
            maximumDistanceCM=0.,maxShapeDelta=0.,renderers={})
        for key,c in zip(SLOTS,self.components):
            mesh=get(c,'skeletal_mesh_asset'if c in self.components[:2]else 'static_mesh')
            self.s['renderers'][key]=dict(asset=path(mesh),cast=get(c,'cast_shadow'),hiddenCaster=get(c,'cast_hidden_shadow'),
                skeleton=path(get(mesh,'skeleton')) if c in self.components[:2] else None,
                anim=cl0(c.get_anim_instance()) if c in self.components[:2] else None)
        self.check('TeamSkeleton',len(self.bones)==70 and len(self.digits)==30)
        self.check('OriginalShadow',all(get(c,'cast_hidden_shadow')and get(c,'cast_shadow')for c in [self.a]+self.components[2:])and not get(self.i,'cast_shadow'))
        for p in SLOTS[:2]:
            z=self.s['renderers'][p]
            self.check('SHOnly','SKEL_SH_01_Cabin' in z['skeleton']and '/Characters/SH07A/'in z['asset']and 'ABP_SH07A'in z['anim'])
        self.check('Neighbour',len(G.get_all_actors_with_tag(trip.w,'Seat_07B'))==1)
        self.last=None
    def check(self,k,ok):
        self.trip.flag(k,self.trip.assertions.get(k,True) and ok)
        if not ok and len(self.s['errors'])<30:self.s['errors'].append([self.trip.n,k])
    def inspect(self):
        t=self.trip;s=self.s;n=t.n
        v=lambda k:get(self.p,k)
        st=v('RideStage');lens=v('LensIndex');out=lens!=0
        self.check('OneOperator',v('B4Local')and self.p==G.get_player_pawn(t.w,0)and t.c==self.p.get_controller())
        hidden=[bool(get(c,'hidden_in_game')) for c in self.components]
        self.check('NoProxy',all(get(o,'hidden')for o in self.proxies))
        self.check('Visible',hidden==[not out,out,not out,not out]and v('SH07Fitted'))
        self.check('Cues',get(t.gi,'LiftReportedStage')==st and get(t.gi,'LiftStageChanges')==st+1)
        s['ticks']+=1
        s['steps'][st]=s['steps'].get(st,0)+1
        if get(self.p,'B4Paused'):s['waiting']+=1
        morph=[[float(c.get_morph_target(k))for k in MORPH]for c in (self.a,self.i)]
        err=max(abs(a-b)for a,b in zip(*morph))
        s['maxShapeDelta']=max(s['maxShapeDelta'],err)
        self.check('SynchronizedSuit',err<.001 and morph[0][0]>0.)
        impulses=[(self.a.get_socket_location(k)-self.i.get_socket_location(k)).length()for k in WATCH]
        s['maximumDistanceCM']=max(s['maximumDistanceCM'],*impulses)
        if self.last is None or self.last[0]!=lens:
            s['swaps']+=self.last is not None
        view=path(t.c.get_view_target())
        if self.last!=(lens,st)or n%HZ==0:
            self.details.append(dict(frame=n,phase=st,lens=lens,visible=[not b for b in hidden],
                target=view,blend=morph[0],difference=impulses,harness=v('Harness'),flight=v('FlightTime')))
        if n>2 and st in (4,5,7):
            self.check('CorrectView',view==path(self.views[lens]if out else self.p))
        self.last=lens,st

