from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

"""Enumerate actual placed components and their resolved material slots,
rather than inferring what's visible from package dependencies.
Never writes a package and safe to run in the read-only supplier project.
"""
import re
def no_addr(value):
    return re.sub(r'0x[0-9A-Fa-f]+','0x___',str(value))
def snap(d):
    registry(d)
    level=LFT if SITE=='source'else DEST
    if ARGS in ('Orbit','Breach','Descent'):level='/Game/Polar/Maps/L_'+ARGS
    ind_map(level,d)
    slots={};counts={};lamps={};sky={}
    for n,a in d['actors'].items():
        if 'settings'in a:a['settings']=no_addr(a['settings'])
        counts[a['class']]=counts.get(a['class'],0)+1
    for a in ACT.get_all_level_actors():
        for c in a.get_components_by_class(u.StaticMeshComponent):
            if not c.static_mesh:continue
            name=a.get_name()+'/'+c.get_name()
            mats=[path(c.get_material(k))for k in range(c.get_num_materials())]
            assert name not in slots,name
            slots[name]=dict(asset=path(c.static_mesh),slots=mats,indices=[str(x)for x in c.get_material_slot_names()],
                root=xyz(c.get_world_location()),angles=rpy(c.get_world_rotation()),scale=xyz(c.get_world_scale()),
                visible=bool(get(c,'visible')),cast=bool(get(c,'cast_shadow')),profile=str(c.get_collision_profile_name()))
        for c in a.get_components_by_class(u.LightComponentBase):
            row={'class':cl0(c)}
            for k in ['cast_shadows','intensity','light_color','volumetric_scattering_intensity','indirect_lighting_intensity','source_radius','attenuation_radius','temperature','mobility','sky_atmosphere_transmittance_min_light_elevation_angle']:
                try:row[k]=no_addr(get(c,k))
                except Exception:pass
            lamps[a.get_name()+'/'+c.get_name()]=row
        if any(k in cl0(a)for k in ['PostProcessVolume','Fog','SkyLight','SkyAtmosphere','Cloud','Directio']):
            sky[a.get_name()]=cl0(a)
    d.update(actual=slots,counts=counts,lamps=lamps,env=sky,
        materials=sum(len(v['slots'])for v in slots.values()))
    dirs=REG.get_assets_by_path('/Game',recursive=True,include_only_on_disk_assets=True)
    d.update(redirect=[str(v.package_name)for v in dirs if str(v.asset_class_path.asset_name)=='ObjectRedirector'])
    d['missing']={k:[i for i in vs if i not in d['refs']]for k,vs in d['refs'].items()if any(i not in d['refs']for i in vs)}
    source=RAW if SITE=='source'else LOC
    if ARGS in ('Orbit','Breach','Descent'):return
    seq=asset(source+'/Environment/LFT/LS_LFT_Ascent')
    d['movie']=dict(bindings=[[v.get_id().export_text(),str(v.get_name())]for v in seq.get_bindings()],
        rate=no_addr(seq.get_display_rate()),resolution=no_addr(seq.get_tick_resolution()),
        start=seq.get_playback_start(),end=seq.get_playback_end())
    tag=[a for a in ACT.get_all_level_actors()if'B4_PortTransfer'in [str(k)for k in a.tags]]
    if tag:
        c=tag[0].get_component_by_class(u.BoxComponent)
        d['trigger']=dict(position=xyz(c.get_world_location()),half=xyz(c.get_scaled_box_extent()),profile=str(c.get_collision_profile_name()))
    stamp('actors '+str(len(d['actors']))+' meshes '+str(len(slots))+' materials '+str(d['materials'])+' lights '+str(len(lamps)))
run(snap)

