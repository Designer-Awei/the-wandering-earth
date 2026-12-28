"""Dressing and practicals, applied only to the story freight hangar.
Keep the actor IDs, authored lighting cues, moving doors and walkable proxies.
"""
from ps_foundryart import *
L=BASE+'/Maps/L_Breach'
def fd(name):return load(FOLDER+'/M_FD_'+name)
def finish(base):
    keys=['Deck','Load','Wall','Sill','Clad']
    use={k:fd(k) for k in keys};suited=fabric()
    retired={}
    totals=Counter();assign=Counter()
    alloys={'SM_PS_'+k:'Wall'for k in ['Bulkhead','Rib','Truss','Conduit','Frame','Portal','Rail']}
    alloys.update(SM_PS_Deck='Deck',SM_PS_Locker='Load',SM_PS_Dock='Load')
    cabinet={k:'Clad' for k in ('SM_LFT_01_TechBay','SM_ICE_01_Pod','SM_ICE_03_ApronBlock','SM_COR_03_Caliper','SM_PS_Lander')}
    cabinet['SM_LFT_01_Tile']='Sill'
    def variant(k,orig):
        sig=(k,tag(orig))
        if sig in retired:return retired[sig]
        if not isinstance(orig,u.MaterialInstanceConstant) or tag(orig.get_base_material())!=HULL:return None
        path=FOLDER+'/MI_FD_'+k+'_'+orig.get_name().removeprefix('MI_')
        if AS.does_asset_exist(path):
            instance=load(path)
        else:
            instance=AS.duplicate_asset(tag(orig),path)
            assert instance,tag(orig)
            instance.modify();TES.set_material_instance_parent(instance,use[k])
            TES.update_material_instance(instance);save(instance)
        assert instance.get_base_material()==use[k],path
        retired[sig]=instance
        return instance
    def apply(a,c,pair):
        r=False
        for i,oldmat in enumerate(list(c.get_materials())):
            if not oldmat:continue
            nextmat=pair(oldmat)
            if nextmat is not None and oldmat!=nextmat:
                if not r:a.modify();c.modify()
                c.set_material(i,nextmat)
                assert c.get_material(i)==nextmat
                r=True
        return r
    # Authored module labels repeat. The UObject IDs are distinct.
    for a in ACTORS.get_all_level_actors():
        label=a.get_actor_label()
        if label.startswith('PS07_Crew_'):
            for c in a.get_components_by_class(u.SkeletalMeshComponent):
                if apply(a,c,lambda v:suited.get(v.get_name())):assign['D17']+=1
                if any((x and x.get_name()=='M_FD_Canvas')for x in c.get_materials()):totals['D17']+=1
        if not label.startswith('PS07_') or label.startswith('PS07_R4_') or not isinstance(a,u.StaticMeshActor):continue
        c=a.static_mesh_component
        if not c.static_mesh:continue
        m=c.static_mesh.get_name()
        if m in alloys:
            k=alloys[m]
            if apply(a,c,lambda v:use[k]if v.get_name()=='M_PS_Alloy'else None):assign[k]+=1
        elif m in cabinet:
            k=cabinet[m]
            if apply(a,c,lambda v:variant(k,v)):assign[k]+=1
        else:continue
        if any(v and tag(v).startswith(FOLDER+'/')for v in c.get_materials()):totals[k]+=1
    log(('finishes',dict(totals),dict(assign)))
    assert totals['Deck']>=105 and totals['Load']>=9 and totals['Sill']>=280 and totals['Clad']>=10,totals
    return dict(totals=dict(totals),changes=dict(assign),new_materials=len(retired))
def at(base,name,kind,loc,rot=None):
    label='FD07_'+name
    a=base.get(label)
    if a is None:
        a=ACTORS.spawn_actor_from_class(kind,V(*loc),rot or R())
        a.set_actor_label(label)
        a.set_folder_path('10 | Light/Terminal')
    assert isinstance(a,kind)
    a.modify();a.set_actor_location_and_rotation(V(*loc),rot or R(),False,True)
    return a
def lighting(base):
    # Cool broad light from the service gallery. Sodium practicals break up the
    # run on the crane side. The entry and final gate stay neutral.
    lights={
    'Inspection':(183,(252,226,193),248,87,990,True),
    'Hoist':(243,(207,228,241),465,94,1356,True),
    'Racking':(157,(255,201,139),267,96,1015,True),
    'Threshold':(212,(210,227,236),376,111,1253,True),
    'Exit':(111,(243,220,192),234,78,914,True),
    'Glint':(14,(167,207,238)),
    'CaseLight':(19,(211,228,239)),
    'CrateKey':(79,(219,229,235),183,72,635,True),
    'Counter':(47,(185,215,238),185,91,676,False),
    'Rim':(69,(255,206,143),250,69,862,False),
    'Triage':(109,(246,227,199)),
    'PanelRim':(58,(186,214,232)),
    'LiftRim':(45,(251,195,132)),
    'Transit_-1':(23,(195,220,241)),
    'Transit_1':(16,(253,199,152)),
    'H47_CabKey':(104,(211,226,236))}
    for i in range(5):
        lights['Safe_'+str(i)]=([72,86,67,113,77][i],(159,205,225))
        lights['Freight_'+str(i)]=([57,118,67,84,54][i],(255,192,121))
        if i%2==0:lights['Pilot_'+str(i)]=(19,(182,213,233))
        else:lights['Bed_'+str(i)]=(10,(244,174,113))
    for j in (0,3):
        for i in (0,1):
            for sign in (-1,1):lights['Cove_%d_%d_%d'%(j,i,sign)]=(62 if i else 54,(204,221,237))
    def setup(a,d):
        a.modify();c=a.get_component_by_class(u.LightComponent);c.modify()
        v,rgb,*rem=d
        props(c,light_color=u.Color(r=rgb[0],g=rgb[1],b=rgb[2],a=255),intensity=float(v))
        if rem:
            w,h,r,shadow=rem
            props(c,source_width=float(w),source_height=float(h),attenuation_radius=float(r),cast_shadows=shadow)
            if shadow:props(c,contact_shadow_length=.033)
    for name,d in lights.items():setup(base['PS07_'+name],d)
    added=[
     ('DockWash',(-7168,-454,392),(-7427,154,82),(72,(218,231,237),168,56,919,True)),
     ('Reflected',(-7433,426,286),(-6965,-77,105),(31,(249,231,201),296,138,888,False)),
     ('Broadside',(-4952,-776,487),(-5401,148,97),(105,(205,225,235),350,173,1310,False)),
     ('Carry',(-2903,675,420),(-3555,-236,74),(75,(240,222,191),365,145,1183,False))]
    for name,pos,target,d in added:
        rot=u.MathLibrary.find_look_at_rotation(V(*pos),V(*target))
        a=at(base,name,u.RectLight,pos,rot)
        c=a.get_component_by_class(u.RectLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        props(c,intensity_units=u.LightUnits.CANDELAS)
        setup(a,d)
    return list(lights)+[r[0]for r in added]
def air(base):
    # Local density only. A small amount of light scatter separates the back
    # of the freight lane from the first cover without changing the snowfield.
    for name,x,r,ext,light in [('Bridge',-5531,3.72,.142,(.052,.064,.072)),('Winch',-3121,3.38,.146,(.066,.067,.065))]:
        v=at(base,name,u.LocalFogVolume,(x,83,303))
        v.set_actor_scale3d(V(r,r,r))
        c=v.get_component_by_class(u.LocalFogVolumeComponent);c.modify()
        props(c,radial_fog_extinction=ext,height_fog_extinction=0.,fog_phase_g=.14,
             fog_albedo=u.LinearColor(.171,.173,.177,1.),fog_emissive=u.LinearColor(*light,1.))
    pp=base['PP_LFT'];pp.modify()
    s=get(pp,'settings')
    for k,x in dict(bloom_intensity=.34,ambient_occlusion_intensity=.747,auto_exposure_bias=.203,
                    vignette_intensity=.196,color_saturation=u.Vector4(1.,1.,1.,.876),
                    color_contrast=u.Vector4(1.,1.,1.,.975),film_toe=.492,
                    film_shoulder=.279,scene_fringe_intensity=0.).items():
        props(s,**{'override_'+k:True,k:x})
    props(pp,settings=s)
def run():
    assert W.name=='B5_Foundry' and E==W/'PolarShift_R4'
    assert LEVEL.load_level(L)
    base={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    skins=finish(base)
    bulbs=lighting(base)
    air(base)
    assert LEVEL.save_current_level()
    return dict(chapter=L,skins=skins,changed=len(bulbs))
