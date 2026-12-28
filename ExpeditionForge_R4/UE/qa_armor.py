"""Input-only ship, core and shield metrics. Drive the same return as the regular campaign."""
from qa_starlane import *
import qa_starlane,bastion_plan
class Case(qa_starlane.Case):
    wave_limit=112.
    journey_limit=250.
    def prepare(self):
        super().prepare()
        self.capital=cl(bastion_plan.FRIGATE)
        self.pick=cl(bastion_plan.OUTRIDER)
    def enter(self):
        super().enter()
        self.ships=sorted(G.get_all_actors_of_class(self.r.world,self.capital),key=lambda a:get(a,'Order'))
        self.ion=ARG.lower().startswith('ion')
        self.wants='bow' in ARG.lower() or 'plate' in ARG.lower()
        self.weak='bow' in ARG.lower()
        self.patrol='patrol' in ARG.lower()
        self.aimed_patrol=None
        self.background=[a for a in G.get_all_actors_of_class(self.r.world,self.pick)
                         if get(a,'Capital')and not get(a,'Relief')]
        self.loghits=self.report['armor']={}
        self.prev={};self.readings={}
        self.times={}
        self.stats=[('v'+str(get(o,'Order')),o)for o in self.ships]+[('slot'+str(get(o,'WingSlot')),o) for o in self.actors if get(o,'Design')>=4]
    def select(self,n,keys):
        if self.ion and get(self.p,'Checkpoint')==7 and not get(self.p,'IsIon') and not get(self.p,'Changing'):
            keys.pop('LeftMouseButton',None)
            if n%4==2:keys['Two']=1
        super().select(n,keys)
    def aim_ship(self,n,t,kc,aim):
        wave=get(self.p,'RaidWave')
        if self.patrol and wave==1:
            cam=self.r.cam.get_camera_location()
            if not self.aimed_patrol:
                for a in sorted(self.background,key=lambda x:(x.get_actor_location()-cam).length()):
                    if not get(a,'Attackable') or get(a,'Dormant'):continue
                    hit=u.SystemLibrary.line_trace_single(self.r.world,cam,a.get_actor_location(),u.TraceTypeQuery.TRACE_TYPE_QUERY1,
                        False,[self.p],u.DrawDebugTrace.NONE,True)
                    if not hit:continue
                    h=hit.to_tuple() if hasattr(hit,'to_tuple')else hit.break_hit_result() if hasattr(hit,'break_hit_result')else tuple(hit)
                    if h[0] and h[9]==a:
                        self.aimed_patrol=a
                        self.stats.append(('patrol',a))
                        break
            if self.aimed_patrol and not get(self.aimed_patrol,'Dormant'):
                if aim(self.aimed_patrol.get_actor_location(),.78) and not get(self.p,'Reloading'):kc['LeftMouseButton']=1
                return True
        if not self.wants or wave not in (1,2):return False
        a=self.ships[wave-1]
        if not get(a,'Attackable') or get(a,'Dormant'):return False
        # On a head-on approach the keel centre is directly behind the red magazine.
        point=get(a,'Boiler') if self.weak else a.get_actor_location()
        if not self.weak and wave==1:point=point-a.get_actor_right_vector()*990.
        if aim(point,1.35) and not get(self.p,'Reloading'):kc['LeftMouseButton']=1
        return True
    def frame(self,n,t):
        if get(self.p,'Checkpoint')==7:
            for name,o in self.stats:
                hp=get(o,'Integrity')
                if name not in self.loghits:
                    self.loghits[name]=dict(hp=hp,hits=0,events=[],killed=False,fractures=0,magazine=0)
                    self.prev[name]=hp
                if hp!=self.prev[name]:
                    r=self.loghits[name];dv=self.prev[name]-hp
                    if name.startswith('v'):r['magazine']=get(o,'MagazineHits')
                    r['hits']+=1
                    r['fractures']+=int(get(o,'ArcBreak'))
                    r['events'].append([n,round(t,3),round(dv,3),round(hp,3),r['magazine'],get(self.p,'IsIon')])
                    self.prev[name]=hp
                    r['killed']=get(o,'Dormant')
                    r['seconds']=round(t-r['events'][0][1],3)
        end=super().frame(n,t)
        if end:
            x=self.loghits
            checks=self.report['assertions']
            checks.update(nodes=all(x['slot'+str(i)]['hits']==(11 if self.ion else 14) for i in (4,5,6)),
                core=x['slot7']['hits']==(36 if self.ion else 48),no_turret=not get(self.p,'BastionVisits'),
                weapon=all(all(event[-1]==self.ion for event in a['events'])for a in x.values()),
                break_once=all(a['fractures']==1 for a in x.values()if a['killed']),
                survived=get(self.p,'AtReturn') and get(self.p,'Rescued'))
            if self.wants:
                checks['hulls']=all(x[k]['killed'] and x[k]['hits']>=20 for k in ('v1','v2'))
                checks['weakspot']=all((x[k]['magazine']>0)==self.weak for k in ('v1','v2'))
            if self.patrol:checks['patrol']=x['patrol']['killed'] and x['patrol']['hits']==(25 if self.ion else 34)
            assert all(checks.values()),checks
        return end
