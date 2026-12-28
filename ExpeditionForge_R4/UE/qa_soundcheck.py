"""Read-only voice and movement measurements over the physical key/mouse route."""
import qa_bastion
from qa_bastion import *
class Case(qa_bastion.Case):
    def prepare(self):
        super().prepare()
        self.shipclass=cl(plan.OUTRIDER)
    def enter(self):
        super().enter()
        self.fleet=list(G.get_all_actors_of_class(self.r.world,self.shipclass))
        self.tracked=[a for a in self.fleet if get(a,'CloseFlight')]
        self.curves=self.report['score_gain']=[]
        self.passes=self.report['drive_motion']=[]
        self.hitlog=self.report['ship_sound']=[]
        self.last=-1
        self.marks={};self.inflight=[]
        self.report['group_leads']=[round(get(a,'Offset'),3) for a in self.fleet if get(a,'LeadShip')]
        self.report['pass_leads']=[round(get(a,'Offset'),3) for a in self.tracked]
        assert len(self.tracked)==4 and len(self.report['group_leads'])==17,self.report['pass_leads']
        self.report['attenuation']=[get(get(a,'Flypast'),'attenuation_settings').get_name()for a in self.tracked]
    def capture(self,n,t):pass
    def record(self,n,t):
        super().record(n,t)
        s=lambda k:get(self.node,k)
        a=lambda k:get(self.cannon,k)
        state=get(self.p,'Checkpoint')
        q=round(t,4)
        if state>=5 and n%max(1,HZ//15)==0:
            tracks=('Pulse','March','Crest','Heavy','ClearSky','Horizon')
            levels=[get(get(self.cannon,'Track'+k),'volume_multiplier')for k in tracks]
            alive=[get(self.cannon,'Track'+k).is_playing()for k in tracks]
            self.curves.append([n,q,state,s('RaidWave'),s('BastionComms'),get(self.p,'VoiceCode'),s('Severed'),
                  *[round(a(k),4) for k in ('ScoreEnvelope','MusicSpace','VoiceSpace')],*[round(z,5) for z in levels],alive])
            ear=self.r.cam.get_camera_location()
            right=u.MathLibrary.get_right_vector(self.r.cam.get_camera_rotation())
            for j,obj in enumerate(self.tracked):
                if not get(obj,'WakeOpen'):continue
                source=get(obj,'Flypast')
                part=source.get_world_location()
                to=part-ear
                self.passes.append([j,n,q,round(to.length(),2),round(to.dot(right)/max(to.length(),1.),4),
                               round(get(obj,'WakePitch'),4),round(get(obj,'WakeLevel'),4),source.is_playing(),
                               round((part-obj.get_actor_location()).length(),2)])
        if state>=5 and n%max(1,HZ//5)==0:
            totals=[sum(get(x,k) for x in self.fleet)for k in ('SalvoCues','RipCues','Passes')]
            glances=sum(get(x,'Glances')for x in self.actors)
            self.hitlog.append([n,q,*totals,glances,s('VanguardSalvos')])
    def frame(self,n,t):
        done=super().frame(n,t)
        if done:
            checks=self.report['assertions']
            levels=self.curves
            before=[a for a in levels if a[2] in (6,7) and not a[6]]
            after=[a for a in levels if a[6]]
            passes=[p for p in self.passes if p[6]>.08]
            checks.update(
                one_score=get(self.cannon,'ScoreEntrances')==1,
                four_stems=all(max(a[10+j]for a in before if a[3]==j+1)>.095 for j in range(3)) and max(a[15]for a in before if a[3]==3)>.14,
                release=bool(after) and not get(self.cannon,'Scoring') and get(self.cannon,'ResolvedScore') and max(*after[-1][10:13],after[-1][15])<.002,
                no_fleet_after_rescue=self.hitlog[-1][2:5]==self.hitlog[-30][2:5],
                near_and_far=self.hitlog[-1][2]>40 and self.hitlog[-1][3]>1 and self.hitlog[-1][4]>=5,
                moving_source=bool(passes) and max(p[8]for p in passes)<1.2,
                approach=min(p[5]for p in passes)<.895 and max(p[5]for p in passes)>1.127,
                prefire_dip=sum(a[8]<.19 for a in before)>12)
            if os.environ.get('R4_SOUND_MIX')=='1':
                checks.update(active_voices=any(all(r[-1][:3]) and r[-1][5]for r in before) and any(p[7]for p in passes),
                      cessation=not any(after[-1][-1]),resolved_tail=any(a[-1][4]for a in after))
            assert all(checks.values()),checks
        return done
