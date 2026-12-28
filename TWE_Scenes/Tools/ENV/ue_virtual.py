"""Generate virtualized geometry for selected opaque rigid meshes.
The FBX and Blender data retain the authored full-resolution surfaces.
"""
from ue_assets import *
GROUPS={
    'terrain':{'ICE-08':{*(f'Range{i:02d}' for i in range(8)),
                         'Annex','Firn','Moraine','Granite','Fins','Inlets','Stack','Berm','DriftLip','Crust','Depot','Carrier','Lineway','Crane'}},
    'drive':{'ICE-01':{'Tire','Backbone','Hopper','TipperCab','ServiceDeck','Pod','Power','Outfit','Racks'},
             'ICE-02':{'CabFrame','Console','Yoke','Auxiliaries'},
             'ICE-03':{'Pier','Lintel','Closed','Override','Flood','Access','Curb'}},
    'cabin':{'LFT-01':{'Panoramic','Handrail','Headlining','TechBay','Aft'},
             'LFT-02':{'Sled','Shoe','Suspension','District'},'LFT-04':{'N6','Sensor','Cradle'}},
    'bore':{'COR-01':{'PortRings','Belvedere'},'COR-02':{'MainSpindle','BaseRotor','MiddleRotor','UpperRotor'},
            'COR-03':{'Caliper'},'COR-04':{'Plinth'}},
    'array':{'ORB-01':{'Collar','Tunnel','Interlock','Manifold0','Manifold1','Loom','Neck','Shroud','PressureDial'},
             'ORB-02':{'Warren','Struts','Dock','SpinKeel'},'ORB-08':{'Reel'}}
}
DEFAULT='terrain'
def virtualize(records,mats,groups=None):
    enabled=set((groups if groups is not None else os.getenv('TWE_VIRTUAL',DEFAULT)).split(','))
    changed=0
    for group,sets in GROUPS.items():
        for asset,keys in sets.items():
            if asset not in records:continue
            for key in sorted(keys):
                meta=records[asset]
                if key not in meta['meshes']:continue
                data=meta['meshes'][key]
                mesh=load(mesh_path(meta,data))
                if not mesh:continue
                nanite=SM.get_nanite_settings(mesh)
                target=group in enabled and data['collision']!='complex'
                if target:
                    for slot in mesh.static_materials:
                        mat=slot.material_interface
                        parent=mat.get_editor_property('parent') if isinstance(mat,u.MaterialInstanceConstant) else mat
                        if parent.get_editor_property('blend_mode') not in (u.BlendMode.BLEND_OPAQUE,u.BlendMode.BLEND_MASKED):
                            u.log('TWE_BYPASS_NANITE '+data['name']+' '+mat.get_name())
                            target=False
                            break
                pristine=(target and key in ('Tire','Backbone','Outfit'))
                change_proxy=pristine and nanite.get_editor_property('fallback_relative_error')>0.
                if nanite.get_editor_property('enabled')==target and not change_proxy:continue
                if pristine:
                    # SceneCapture2D can render the fallback mesh at the door.
                    # A decimated tyre edge would lose its individual cleats.
                    nanite.set_editor_properties(dict(fallback_target=u.NaniteFallbackTarget.PERCENT_TRIANGLES,
                                                      fallback_relative_error=0.,fallback_percent_triangles=1.))
                u.log('TWE_VIRTUAL '+str(target)+' '+data['name'])
                nanite.set_editor_property('enabled',target)
                SM.set_nanite_settings(mesh,nanite,True)
                save(mesh)
                changed+=1
    u.log('TWE_NANITE_CHANGES '+str(changed))
