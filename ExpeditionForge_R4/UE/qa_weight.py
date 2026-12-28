"""Measure local suit pose, world velocity, balance and the independent camera under native key input."""
import qa_raw
from core import *
class Case(qa_raw.Case):
    def enter(self):
        super().enter()
        self.d=[];self.r.doc['samples']=self.d
    def frame(self,n,t):
        s=n/HZ;p=self.p;r=self.r
        v=lambda k:get(p,k)
        def pos(k):
            q=p.mesh.get_socket_transform(k,u.RelativeTransformSpace.RTS_ACTOR)
            return [round(y,3) for y in xyz(q.translation)]
        def c(k,b,x):self.checks[k]=[bool(b),x]
        gear=['Outside','StasisPhase','GlideSuit','BoostSuit','ArrestSuit','BankSuitL','BankSuitR','UpSuit','DownSuit','DriftSpeed','DriftBank','DriftPitch','DriftTurn','SpeedKick','EyeFov','WindRoll','BumpCount','HeatLevel','ThrustAlpha','VentHeat']
        snap={k:round(v(k),4)for k in gear}
        for bone in ['foot_l','foot_r','pelvis','head','hand_l','hand_r','calf_l','calf_r']:snap[bone]=pos(bone)
        snap.update(n=n,t=s,p=xyz(p.get_actor_location()),v=xyz(v('Inertia')),eye=xyz(r.cam.get_camera_location()))
        particulate=v('IceDust')
        snap['rime_pos']=xyz(particulate.get_world_transform().translation)
        snap['rime_hidden']=bool(get(particulate,'hidden_in_game'))
        self.d.append(snap)
        keys={}
        for k,a,b in [('W',.72,1.66),('LeftShift',.79,1.53),('F',2.41,3.13),('D',3.3,4.13),('LeftControl',4.35,4.97),
                      ('A',5.39,6.28),('F',6.65,7.53),('SpaceBar',7.9,8.6),('F',8.74,9.46),('LeftMouseButton',9.89,10.54),('RightMouseButton',9.98,10.47)]:
            if round(a*HZ)<=n<round(b*HZ):keys[k]=1
        if 1.69<s<2.26:keys['MouseX']=57./(.105*HZ*.57)
        if 5.51<s<5.94:keys['MouseY']=-27./(.105*HZ*.43)
        self.select(n,keys)
        if s>=11.35:
            for tag in ['StasisPhase','BoostSuit','ArrestSuit','GlideSuit','BankSuitL','BankSuitR','DownSuit','UpSuit','VentHeat']:
                val=max(a[tag] for a in self.d)
                c(tag,val>.45,val)
            for tag,limit in [('DriftTurn',3.),('DriftBank',6.),('DriftPitch',5.),('SpeedKick',26.),('WindRoll',2.1)]:
                val=max(abs(a[tag])for a in self.d);c(tag,val>limit,val)
            for bone,lim in [('foot_l',46.),('foot_r',38.),('head',15.),('calf_l',26.),('calf_r',26.)]:
                array=[d[bone]for d in self.d if d['t']>.2]
                extent=[max(ax)-min(ax)for ax in zip(*array)]
                c(bone,math.hypot(*extent)>lim,extent)
            c('speed_fov',max(a['EyeFov']for a in self.d)>92.,max(a['EyeFov']for a in self.d))
            c('counterthrust',max(a['DriftSpeed']for a in self.d if 1.<a['t']<1.7)>440. and self.d[round(HZ*3.13)]['DriftSpeed']<110.,[self.d[round(HZ*t)]['DriftSpeed']for t in (1.64,2.32,3.13)])
            c('anchored',all(math.hypot(*a['rime_pos'])<.01 for a in self.d[5:]),max(math.hypot(*a['rime_pos'])for a in self.d[5:]))
            c('visibility',not any(a['rime_hidden']for a in self.d[5:]),self.d[-1]['rime_hidden'])
            c('continuous_body',all(a['Outside']>.99 for a in self.d[10:]),v('Outside'))
            c('settle',v('HeatLevel')<.01 and not v('FXEnabled'),v('HeatLevel'))
            errors=[k for k,(ok,e) in self.checks.items() if not ok];r.doc['failures']=errors
            assert not errors,errors
            return True