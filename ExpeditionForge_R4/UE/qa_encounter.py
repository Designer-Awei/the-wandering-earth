"""Exercise a real AI wave through the pilot controls and gameplay traces."""
from core import *
from sector import FOE
class Case:
    def __init__(self,r):self.r=r
    def prepare(self):self.foe=cl(FOE)
    def enter(self):
        self.a=self.r.pawn;self.space=MAP.endswith('Drift');self.r.drive()
        self.enemies=list(u.GameplayStatics.get_all_actors_of_class(self.r.world,self.foe))
        self.enemies.sort(key=lambda x:get(x,'Offset'))
        self.stats=[];self.tests={}
        self.r.doc.update(count=len(self.enemies),trace=self.stats,assertions=self.tests)
        self.log=set();self.wasred=False;self.sawstun=False;self.sawflash=False
    def frame(self,n,t):
        a=self.a;r=self.r;v=lambda k:get(a,k)
        def test(k,b,o):self.tests[k]=[bool(b),o]
        def snapshot(note):
            e=self.enemies
            self.stats.append([round(t,2),note,
                [round(v(i),2)for i in ['Life','Dings','OfflineCount','TotalHits','TotalPulses','InSpace','Checkpoint','ActiveCharge']],
                [[round(get(ob,i),2)for i in ['Integrity','Alert','ClearSight','Focusing','Shock','Discharges','Confirmed','Dormant']] for ob in e[:3]]])
        if n==5:
            test('spawns',len(self.enemies)==7,len(self.enemies))
            test('variants',len(set([get(z,'Prowler') for z in self.enemies]))==2,1)
            snapshot('start')
        if n==9:r.drive('Pulse pPulse');return
        if not self.space and 11<n<91:r.drive('',0.,-1.);return
        if n%23==0 and t>6.7:
            q=self.enemies[0]
            m0=get(q,'Casing')
            self.r.doc.setdefault('ray',[]).append([n,xyz(a.get_actor_location()),xyz(q.get_actor_location()),xyz(v('RayOrigin')),xyz(v('RayEnd')),xyz(m0.get_world_transform().translation),str(m0.get_collision_enabled())])
        up=self.enemies[:2]
        if any(get(b,'Focusing')for b in up):self.wasred=True
        if any(get(b,'Shock')>.06 for b in up):self.sawstun=True
        if any(get(b,'FlashAge')<=.089 for b in up):self.sawflash=True
        if n%HZ==0:snapshot('.')
        if t<6.3:r.drive('Brake');return
        if t>6.3 and 1 not in self.log:
            self.log.add(1)
            test('warning',self.wasred,self.wasred);test('flash',self.sawflash,self.sawflash)
            test('return_damage',v('Life')<100. and v('Dings')>0,v('Dings'))
        if 6.3<t<6.7:r.drive('Brake');return
        live=[b for b in up if not get(b,'Dormant')]
        if not live or t>18.2:
            r.drive('Brake')
            if 3 not in self.log:self.log.add(3);self.end=t;snapshot('defeat')
            if t-self.end<.59:return
            test('stun',self.sawstun,self.sawstun)
            test('two_units',not live,len(live))
            test('hits',v('TotalHits')>1,v('TotalHits'))
            test('disabled',v('OfflineCount')>=2,v('OfflineCount'))
            test('collider',all(not x.get_actor_enable_collision()for x in up),True)
            snapshot('end')
            failed=[k for k,i in self.tests.items()if not i[0]]
            self.r.doc.update(errors=failed)
            assert not failed,failed
            return True
        b=live[0]
        centre=b.get_actor_location()
        if not get(b,'Prowler'):centre.z+=24.
        pos=self.r.cam.get_camera_location()
        d=u.MathLibrary.find_look_at_rotation(pos,centre);q=self.r.cam.get_camera_rotation()
        shift=u.MathLibrary.normalized_delta_rotator(d,q)
        aim=v('Zoom');gain=.105*(1.-aim*.32)
        x=shift.yaw/gain;y=shift.pitch/gain
        keys='Aim Brake'
        if abs(shift.pitch)+abs(shift.yaw)<1.55:keys+=' Pulse'
        self.r.drive(keys,dx=x,dy=y)
