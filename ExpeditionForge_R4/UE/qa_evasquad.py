"""Exterior gameplay acceptance. Native key events only, no property edits.
Run evasquad:keys:contact --pie --storyorbit --30 for the handheld route.
The variant evasquad:keys:convoy leaves the pilot intent on the chapter targets.
"""
from qa_starlane import Case as Orbit,G,c
from sector import *
import eva_plan
import itertools
class Case(Orbit):
    def prepare(self):
        super().prepare()
        self.team=cl(eva_plan.SQUAD);self.channel=cl(NODE)
        # EditorAssetLibrary is not available in a running PIE world.
        # Resolve the optional deployment class here, before play begins.
        self.geometry='geometry'in TAG.lower()
        self.carrierBoneRange=650. if 'geometrydeep'in TAG.lower() else 225.
        carrier=GAME+'/BP_PS_Vanguard'
        self.frigate=cl(carrier) if self.geometry and AS.does_asset_exist(carrier) else None
    def enter(self):
        super().enter()
        self.relay=next(iter(G.get_all_actors_of_class(self.r.world,self.channel)))
        self.teamlist=sorted(G.get_all_actors_of_class(self.r.world,self.team),key=lambda a:(get(a,'Allied'),get(a,'TacticalId')))
        self.watch='convoy' in TAG
        self.turret=None;self.target=None;self.locked=False;self.best=None
        self.old={};self.voices=[];self.projection=[];self.hits=[]
        self.events0=[];self.peakVisible=0;self.peakCam=0;self.waves=set();self.peakAll=0
        self.peakVolley=0;self.mero=0;self.ally_harm=0
        self.wave_limit=67.;self.journey_limit=178.
        self.report.update(profiles=self.projection,history=self.events0,contact=self.hits)
        assert len(self.teamlist)==16
        self.torsos={a:get(a,'PanelTorso')for a in self.teamlist[:8]}
        self.meshes=[a.get_component_by_class(u.SkeletalMeshComponent)for a in self.teamlist]
        self.report['visible_body_assets']=[mesh.get_skeletal_mesh_asset().get_name() for mesh in self.meshes]
        self.motion={};self.report['suitMotion']=self.motion
        self.sockets=[get(a,'Tool')for a in self.teamlist]
        self.fittings=[get(a,'FlightPack')for a in self.teamlist]
        self.geometrySample=[];self.inspected=set()
        if self.geometry:
            self.report['nearPasses']=self.geometrySample
            self.report['geometrySchema']=3
            self.report['carrierBoneRange']=self.carrierBoneRange
            self.shipFrames=[];self.report['carrierPose']=self.shipFrames
            self.hullFrames=[];self.report['carrierBoxes']=self.hullFrames
            self.vessels=list(G.get_all_actors_of_class(self.r.world,self.frigate)) if self.frigate else []
            self.report['carrierCount']=len(self.vessels)
            self.panels={a:[c for c in a.get_components_by_class(u.CapsuleComponent)
                                if c.get_name().startswith('Panel')] for a in self.teamlist}
            assert all(len(v)==13 for v in self.panels.values())
    def score(self):
        return {name:get(self.relay,name) for name in eva_plan.SCORES.split()}
    def select(self,n,keys):
        # Track one real sliding target for a bounded part of the first wave.
        p=self.p
        if (keys and not self.watch and get(p,'RaidWave')==1 and 3.91<get(p,'RaidAge')<13.87
                and get(self.relay,'EvaPilotKills')<1):
            valid=[a for a in self.teamlist[:8]if get(a,'Attackable')and get(a,'MarkVisible')and not get(a,'Dormant')]
            if self.target not in valid:self.target=min(valid,key=lambda a:get(a,'Distance'),default=None)
            if self.target:
                a=self.target;cam=self.r.cam.get_camera_location()
                point=self.torsos[a].get_world_location()+get(a,'Velocity')*(1.08/HZ)
                basis=(p.get_actor_forward_vector(),p.get_actor_right_vector(),p.get_actor_up_vector())
                x,y,z=[(point-cam).dot(b)for b in basis]
                yaw=math.degrees(math.atan2(y,x));pitch=math.degrees(math.atan2(z,math.hypot(x,y)))
                gain=.473/max(.01,get(p,'LookScale')*(1.-.32*get(p,'Zoom')))
                for name in ('LeftMouseButton','MouseX','MouseY','R'):keys.pop(name,None)
                for key,angle in [('MouseX',yaw),('MouseY',pitch)]:
                    if abs(angle)>.009:keys[key]=round(max(-87.,min(87.,angle*gain)),4)
                if max(abs(yaw),abs(pitch))<.213 and not get(p,'Reloading'):keys['LeftMouseButton']=1
                if n%4==0:self.hits.append([n,get(a,'TacticalId'),c(point),round(yaw,2),round(pitch,2),
                    round(get(a,'Integrity'),3),get(p,'TotalPulses'),get(p,'MarkTier'),get(a,'PreviousCue')])
        return super().select(n,keys)
    def collect(self,n,w):
        camera=self.r.cam.get_camera_location();rot=self.r.cam.get_camera_rotation()
        if self.geometry:
            for ship in self.vessels:
                if not get(ship,'Attackable') or get(ship,'Dormant'):continue
                axes=[ship.get_actor_forward_vector(),ship.get_actor_right_vector(),ship.get_actor_up_vector()]
                self.shipFrames.append([n,get(ship,'Order'),c(ship.get_actor_location()),
                    [[round(k,6)for k in xyz(axis)]for axis in axes],round(get(ship,'HullScale'),5)])
        eye=V(1370.,1044.,1222.)
        aim=[u.MathLibrary.get_forward_vector(rot),u.MathLibrary.get_right_vector(rot),u.MathLibrary.get_up_vector(rot)]
        fo=math.tan(math.radians(self.r.cam.get_fov_angle()*.5))
        seen=[];projected=[];anchors=[];ab=[]
        for i,a in enumerate(self.teamlist):
            side='B'if i>=8 else'R';lid=side+str(i%8+1)
            pos=a.get_actor_location();dx,dy,dz=xyz(pos-eye)
            x,y,z=[(pos-camera).dot(h)for h in aim]
            visible=get(a,'MarkVisible')and not get(a,'Dormant')
            if get(a,'Engaged'):
                body=self.meshes[i]
                hand=c(body.get_socket_transform('hand_r',u.RelativeTransformSpace.RTS_ACTOR).translation)
                foot=c(body.get_socket_transform('foot_l',u.RelativeTransformSpace.RTS_ACTOR).translation)
                m0=self.motion.setdefault(lid,dict(hand=hand,foot=foot,glove=0.,pack=0.,reach=0.,kick=0.))
                m0['glove']=max(m0['glove'],round((body.get_socket_location('hand_r')-self.sockets[i].get_world_location()).length(),2))
                m0['pack']=max(m0['pack'],round((body.get_socket_location('spine_03')-self.fittings[i].get_world_location()).length(),2))
                m0['reach']=max(m0['reach'],round(math.dist(hand,m0['hand']),2))
                m0['kick']=max(m0['kick'],round(math.dist(foot,m0['foot']),2))
            if visible:
                seen.append(lid)
                if x>0 and abs(y)<x*fo and abs(z)<x*fo*9./16.:projected.append(lid)
            pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy)));yaw=math.degrees(math.atan2(dy,dx))
            if visible and i<8 and abs(yaw)<55 and abs(pitch)<24:anchors.append((lid,pos))
            ab.append([lid,*c(pos),round(get(a,'Integrity'),2),visible,get(a,'Focusing'),get(a,'AimPilot'),
                get(a,'LivePulse'),get(a,'Discharges'),get(a,'Confirmed'),get(a,'Strikes')])
        candidates=[((a-b).length(),i,j) for (i,a),(j,b) in itertools.combinations(anchors,2)]
        pair=min(candidates,default=None)
        if pair is not None and (self.best is None or pair[0]<self.best[0]):self.best=[round(pair[0],1),n,w,pair[1],pair[2]]
        self.peakVisible=max(self.peakVisible,len(seen));self.peakCam=max(self.peakCam,len(projected))
        self.peakAll=max(self.peakAll,sum(get(a,'Engaged')for a in self.teamlist))
        self.peakVolley=max(self.peakVolley,sum(get(a,'LivePulse')for a in self.teamlist))
        self.projection.append([n,w,round(get(self.p,'RaidAge'),2),len(seen),projected,ab])
    def clearance(self,n):
        # Only capture potentially close passes. This observation makes no
        # calls to SetActor*, SetCollision*, damage or other gameplay APIs.
        red=self.teamlist[:8]
        wave=get(self.p,'RaidWave');age=get(self.p,'RaidAge')
        split=(wave==1 and 4.85<=age<=11.82 or wave==2 and age<=3.61)
        def caps(a):
            out=[]
            for cap in self.panels[a]:
                p=cap.get_world_location()
                r,h=cap.get_scaled_capsule_size()
                axis=cap.get_up_vector()*(h-r)
                out.append([cap.get_name().split('_')[0],c(p-axis),c(p+axis),round(r,3)])
            return out
        # Report the actual blocking primitives, including any newly added
        # boxes. The world centre, basis and scaled extents already include
        # non-uniform scale and child transform. Do not scale these twice.
        for ship in self.vessels:
            if not get(ship,'Attackable') or get(ship,'Dormant'):continue
            slots=[]
            for box in ship.get_components_by_class(u.BoxComponent):
                if box.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION:continue
                if box.get_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY)!=u.CollisionResponseType.ECR_BLOCK:continue
                axes=(box.get_forward_vector(),box.get_right_vector(),box.get_up_vector())
                centre=box.get_world_location()
                ext=xyz(box.get_scaled_box_extent())
                slots.append([box.get_name(),c(centre),[[round(k,6)for k in xyz(axis)]for axis in axes],
                              [round(v,3)for v in ext],centre,axes,ext])
            members=[]
            for j,a in enumerate(red):
                if get(a,'Dormant'):continue
                p=a.get_actor_location()
                nearby=False
                for _,_,_,_,centre,axes,ext in slots:
                    delta=p-centre
                    if sum(max(abs(delta.dot(axis))-e,0.)**2 for axis,e in zip(axes,ext))<self.carrierBoneRange**2:
                        nearby=True;break
                members.append([j+1,c(p),caps(a) if nearby else None])
            self.hullFrames.append([n,wave,round(age,4),get(ship,'Order'),[b[:4]for b in slots],members])
        for i,a in enumerate(self.teamlist):
            if i not in self.inspected and get(a,'Engaged'):
                values=self.panels[a]
                active=sum(q.get_collision_enabled()==u.CollisionEnabled.QUERY_ONLY for q in values)
                block=sum(q.get_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY)==u.CollisionResponseType.ECR_BLOCK for q in values)
                solid=sum(q.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)!=u.CollisionResponseType.ECR_IGNORE for q in values)
                self.checks['visibility_'+str(i)]=[(active==0 if i>=8 else active==block==13) and not solid,[active,block,solid]]
                self.inspected.add(i)
        for i,a in enumerate(red):
            if not get(a,'Engaged'):continue
            p=a.get_actor_location()
            for b in red[:i]:
                pair=split and i==3 and b==red[2]
                if get(b,'Engaged') and (pair or (p-b.get_actor_location()).length()<216.):
                    self.geometrySample.append([n,i+1,get(b,'TacticalId'),caps(a),caps(b)])
    def summary(self):
        super().summary()
        self.report['squad']=dict(self.score(),seenThroughRay=self.peakVisible,insideFOV=self.peakCam,
            simultaneous=self.peakAll,bolts=self.peakVolley,closestPair=self.best,observed=sorted(self.waves),
            crew=[dict(id=get(a,'TacticalId'),side='B'if get(a,'Allied')else'R',
                down=get(a,'Dormant'),evac=get(a,'Egress'),volleys=get(a,'Volleys'),fired=get(a,'Discharges'),
                hits=get(a,'Confirmed'),received=get(a,'Strikes'),health=round(get(a,'Integrity'),2)) for a in self.teamlist])
    def frame(self,n,t):
        w=get(self.p,'RaidWave')
        if n==6:
            self.checks['roster']=[all(get(self.relay,k)==a for k,a in zip(eva_plan.ROSTER,self.teamlist)),16]
            self.checks['classes']=[all(m.get_anim_instance()and 'D17'in m.get_anim_instance().get_class().get_name() for m in self.meshes),16]
        if w in (1,2,3):
            self.waves.add(w)
            if n%max(1,HZ//6)==0:self.collect(n,w)
            if self.geometry and n%max(1,HZ//30)==0:self.clearance(n)
        current=self.score()
        if self.old!=current:
            self.events0.append([n,w,round(get(self.p,'RaidAge'),3),current,get(self.p,'MarkTier')])
            self.old=current
        done=super().frame(n,t)
        if done:
            red=self.teamlist[:8];blue=self.teamlist[8:]
            checks=dict(two_teams=all(get(a,'Allied')==(i>=8)for i,a in enumerate(self.teamlist)),
                deployment=self.peakAll==16,all_waves=self.waves=={1,2,3},
                mutual_hits=all(any(get(a,'Confirmed')>0 for a in l)for l in (red,blue)),
                retreat=all(get(a,'Dormant')or get(a,'Egress')for a in self.teamlist),
                protection=not any(row[1]==1 and row[2]<8. and row[3]['EvaPilotHits']for row in self.events0),
                coherent=sum(get(a,'Volleys')for a in self.teamlist)==current['EvaSalvos'],
                losses=sum(get(a,'Dormant')for a in red)==current['EvaRedDown']and sum(get(a,'Dormant')for a in blue)==current['EvaBlueDown'])
            if not self.watch:checks['player_contact']=current['EvaPilotKills']>=1
            checks['rig_motion']=all(m['reach']>2. and m['kick']>1. for m in self.motion.values())
            checks['attachments']=all(m['glove']<15. and m['pack']<1. for m in self.motion.values())
            self.checks.update({k:[bool(v),None]for k,v in checks.items()})
            self.report['squadAccepted']=all(pair[0] for pair in self.checks.values())
        return done

