from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def deck(d):
    target='/Game/Polar/Maps/L_Descent'
    assert SITE=='game' and LEVEL.load_level(target)
    root=W/'Audit'/'Deck'
    root.mkdir(exist_ok=True,parents=True)
    d['meshes']=[]
    for a in ACT.get_all_level_actors():
        if isinstance(a,u.StaticMeshActor):
            c=a.static_mesh_component
            if not c.static_mesh:continue
            o,h=a.get_actor_bounds(False,False)
            if abs(o.x-18)>h.x+50 or abs(o.y+182)>h.y+35 or abs(o.z-18)>h.z+43 or h.x>5000:continue
            ob=c.static_mesh
            hide=bool(get(a,'hidden')or not c.is_visible() or get(c,'hidden_in_game'))
            rec=dict(name=a.get_name(),label=a.get_actor_label(),asset=path(ob),hide=hide,position=xyz(a.get_actor_location()),rotation=rpy(a.get_actor_rotation()),scale=xyz(a.get_actor_scale3d()),
                      materials=[path(c.get_material(i))for i in range(c.get_num_materials())])
            d['meshes'].append(rec)
            if hide:continue
            f=root/(ob.get_name()+'.fbx')
            rec['fbx']=f.name
            if f.exists():continue
            t=u.AssetExportTask()
            t.object=ob;t.filename=str(f);t.automated=True;t.prompt=False;t.replace_identical=True;t.selected=False;t.exporter=u.StaticMeshExporterFBX()
            opt=u.FbxExportOption()
            for k in ('collision','level_of_detail','force_front_x_axis','ascii'):opt.set_editor_property(k,False)
            t.options=opt
            assert u.Exporter.run_asset_export_task(t)
    stamp('Floor candidates '+str([a['label']for a in d['meshes']if not a['hide']]))
run(deck)
