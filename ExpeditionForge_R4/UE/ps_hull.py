"""Use level-local copies for double-sided, triangle-accurate station contact.
Do not change a source mesh that is referenced by the crew's other maps."""
from journeyset import *
from rv_plan import CENTRE,RANGE
BANK=BASE+'/StationContact'
MARK='PS_CONTACT_03'
def relevant(a,src):
    label=a.get_actor_label()
    if get(a,'hidden')or not comp(a).is_visible()or get(comp(a),'hidden_in_game'):return False
    center,extent=[xyz(v)for v in a.get_actor_bounds(False)]
    if any(abs(x-y)>b+r+236. for x,y,b,r in zip(center,CENTRE,extent,RANGE)):return False
    if src.startswith('SM_ORB_02_'):return True
    if src.startswith('SM_ORB_01_'):
        # The moving pair of leaves, throughway and shoulder clearance remain separate.
        return label.startswith(('PS07_Moor_','PS07_Maintenance','PS07_Tethers')) or src.endswith(('_Shroud','_Neck','_Collar'))
    if label.startswith('PS07_Moor_') and src.startswith('SM_LFT_02_'):
        return not src.endswith(('_Chambers','_PurgeJets'))
    return label.startswith(('PS07_LifeDeck','PS07_SafeRail','PS07_TurnedArray','PS07_Sundered'))
def run():
    assert LEVEL.load_level(storyworld(4))
    out={};masked=[];solids={};instances=[]
    write=ARG!='check'
    def surface(m):
        short=m.get_name()
        name=BANK+'/'+short
        if name in solids:return solids[name]
        if not AS.does_asset_exist(name):
            assert write and not m.get_path_name().startswith(BANK)
            cp=AS.duplicate_asset(m.get_path_name().split('.')[0],name)
        else:cp=load(name,u.StaticMesh)
        assert cp and cp.get_path_name()==name+'.'+short
        body=get(cp,'body_setup')
        target=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        assert body,short
        if write and (not get(body,'double_sided_geometry')or get(body,'collision_trace_flag')!=target):
            cp.modify();body.modify()
            props(body,collision_trace_flag=target,double_sided_geometry=True)
            save(cp)
        assert get(body,'double_sided_geometry')and get(body,'collision_trace_flag')==target
        assert math.dist(xyz(cp.get_bounding_box().min),xyz(m.get_bounding_box().min))<.001
        solids[name]=cp
        return cp
    for a in ACTORS.get_all_level_actors():
        if not isinstance(a,u.StaticMeshActor):continue
        label=a.get_actor_label();c=comp(a);m=c.static_mesh
        if not m:continue
        # Retain only the perimeter and the gapless inner pressure seals.
        # Remove AABB proxies that covered free space behind the real girders.
        if (label.startswith('PS07_Moor_') and m.get_name()=='Cube') or label in ('PS07_MaintenanceDeck','PS07_DisabledEnd'):
            if write:
                a.modify();c.modify();retire(a);nocollide(c)
            assert not a.get_actor_enable_collision()
            masked.append(label)
            continue
        if not relevant(a,m.get_name()):continue
        key=m.get_name()
        dest=surface(m)
        if write:
            slots=list(get(c,'override_materials'))
            before=[x.get_path_name()if x else None for x in c.get_materials()]
            a.modify();c.modify()
            if dest!=m:
                st=get(c,'mobility')
                if st!=u.ComponentMobility.MOVABLE:c.set_mobility(u.ComponentMobility.MOVABLE)
                c.set_static_mesh(dest)
                if st!=u.ComponentMobility.MOVABLE:c.set_mobility(st)
                props(c,override_materials=slots)
            assert before==[x.get_path_name()if x else None for x in c.get_materials()]
            a.set_actor_enable_collision(True)
            c.set_collision_profile_name('BlockAll')
            props(c,generate_overlap_events=False,can_ever_affect_navigation=False)
            a.set_editor_property('tags',[*list(a.tags),u.Name(MARK)]if MARK not in list(map(str,a.tags))else list(a.tags))
        assert c.static_mesh==dest and c.is_visible() and a.get_actor_enable_collision(),label
        assert str(c.get_collision_profile_name())=='BlockAll'and MARK in list(map(str,a.tags))
        out[key]=out.get(key,0)+1
        instances.append(label)
    if write:
        ACTORS.set_selected_level_actors([])
        assert LEVEL.save_current_level()
    assert len(instances)>75 and len(masked)>=12,(len(instances),masked)
    return dict(assets=len(out),instances=len(instances),retired=masked,groups=out,labels=instances)
