"""Non-mutating clearance tests against the saved UE collision scene."""
from sector import *
from berth_rows import BOARD,RELEASE,RETURN,CREW_EXIT,sample
from collections import Counter
import math
def inside(v,a,r):return all(abs(x-y)<z for x,y,z in zip(v,a,r))
def run():
    out={}
    for level in ((int(ARG[-1]),)if ARG.startswith('map')else (2,3,4,5)):
        assert LEVEL.load_level(storyworld(level))
        w=EDITOR.get_editor_world()
        actors=list(ACTORS.get_all_level_actors())
        ignore=[a for a in actors if a.get_class().get_name() in ('BP_PS_Lock_C','BP_PS_Hatch_C','BP_PS_Pressure_C','BP_PS_Switch_C','BP_PS_Pilot_C','BP_PS_Climber_C','BP_PS_Airlock_C','BP_PS_Vessel_C','BP_PS_Airdoor_C','BP_PS_Raid_C','BP_PS_Bastion_C')]
        # Movable air seals are tested by an actual transit, not their closed edit-time positions.
        ignore.extend(a for a in actors if a.get_class().get_name()=='BP_PS_TransitLock_C' or a.get_class().get_name().startswith('BP_') and any(k in a.get_actor_label() for k in ('Lock','Outer','Inner','Door','Gate')))
        # An editor commandlet opens an asynchronously compiled scene. Wait for
        # the collision resources rather than interpreting pending bodies as air.
        parts={}
        for a in actors:
            if not isinstance(a,u.StaticMeshActor):continue
            c=a.static_mesh_component;m=c.static_mesh
            if m and a.get_actor_enable_collision()and c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION:
                if m.get_path_name()not in parts:parts[m.get_path_name()]=m.get_num_sections(0)
        current={'ignore':[a.get_actor_label() for a in ignore],'ready':len(parts)}
        def scan(a,b,r,h,skip=ignore):
            v=u.SystemLibrary.capsule_trace_single(w,vector3(a),vector3(b),float(r),float(h),u.TraceTypeQuery.TRACE_TYPE_QUERY1,
                False,skip,u.DrawDebugTrace.NONE,True)
            if v is None:return ''
            info=v.to_tuple()
            if not info[0]:return ''
            return next((k.get_actor_label()for k in info if isinstance(k,u.Actor)),'non-actor')
        def check(name,points,r,h):
            hits=[]
            for j,(a,b) in enumerate(zip(points,points[1:])):
                hit=scan(a,b,r,h)
                if hit:hits.append((j,hit))
            current[name]=dict(steps=len(points)-1,r=r,h=h,intersections=len(hits),actors=Counter(x[1] for x in hits),first=hits[:5],last=hits[-3:])
        def path0(keys,z,n=165):
            a,b=keys[0][0],keys[-1][0]
            return [(x,y,w+z)for x,y,w in (sample(keys,a+(b-a)*j/n)for j in range(n+1))]
        if level in (2,3,5):
            check('approach',[(-680.,0.,163.),(-438.,0.,163.),(-291.,0.,159.),(-65.,0.,159.)],15.,15.)
            check('approach_seats',[(-77.,0.,159.),(210.,0.,159.)],35.,35.)
            if level==3:
                check('camera_in',path0(BOARD,64.),8.,8.)
                check('camera_out',path0(RELEASE,64.),8.,8.)
                # A transverse probe deliberately crosses the back of 07B. Use it
                # as a positive control, separately from the vertical flower case.
                check('backrest_control',[(58.,-130.,103.),(58.,107.,103.)],4.,5.)
                assert current['backrest_control']['actors'].get('Seat_07B')==1
                check('rose_post',[(58.1,83.7,8.),(58.1,83.7,132.)],4.,5.)
                assert current['rose_post']['intersections']==0
                check('lane',[(-59.,143.,110.),(114.,143.,110.)],29.,76.)
            if level==5:
                check('return_eye',path0(RETURN,0.),8.,8.)
                check('crew_exit',path0(CREW_EXIT,99.)[26:],27.,73.)
        if level==4:
            route=read(B/'Checks/orbitPilot.json')
            check('passage',[(-3240.,0.,177.),(-1038.,0.,177.),(-641.,0.,177.),(-271.,0.,177.),(364.,0.,177.)],49.,106.)
            check('eva_departure',route[326:554],34.,34.)
            check('to_survivor',route[1890:2319],34.,34.)
            check('to_airlock',route[2319:2906],34.,34.)
            check('to_return',route[2906:3342],35.,86.)
            check('escort_route',route[2318:2906],46.,102.)
            record=B/'Checks/escorted.json'
            if record.is_file():
                trail=read(record)
                assert len(trail['follow'])>100
                current['suit_source']=trail['source']
                check('recorded_suit',trail['follow'],45.5,102.)
                check('recorded_pilot',trail['pilot'],34.,34.)
            check('plaza',[(7572.,3027.,-635.),(7572.,3027.,-1220.)],25.,35.)
            assert current['plaza']['actors'].get('PS07_LifeDeck')==1, current['plaza']
            evidence={}
            groups={}
            for a in actors:
                if 'PS_CONTACT_03' not in list(map(str,a.tags)):continue
                k=a.static_mesh_component.static_mesh.get_name()
                groups.setdefault(k,[]).append(a)
            for k,items in groups.items():
                center,size=items[0].get_actor_bounds(False)
                c=xyz(center);d=xyz(size)
                seen=[]
                for j in range(3):
                    for offset in [(0.,0.),(.16,.31),(-.61,-.12),(.28,-.24),(-.34,.55),(.79,-.47),(.71,.76),(-.55,.16),(-.18,.04)]:
                        s=list(c)
                        for i in range(2):s[(j+1+i)%3]+=d[(j+1+i)%3]*offset[i]
                        v=list(s);s[j]-=d[j]+74.;v[j]+=d[j]+74.
                        contact=scan(s,v,13.,13.,ignore)
                        if contact in [a.get_actor_label()for a in items]:seen.append([contact,j,list(offset)])
                        if seen:break
                    if seen:break
                evidence[k]=seen
            current['contact']=evidence
        out[MAIN[level]]=current
    return out
