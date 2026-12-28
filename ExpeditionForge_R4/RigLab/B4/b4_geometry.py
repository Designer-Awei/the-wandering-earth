"""Export selected native interaction surfaces in local coordinates for offline geometry checks."""
from b4_survey import *
def run():
    d=Q/'Geometry/FBX';d.mkdir(parents=True,exist_ok=True)
    out={}
    for key in 'ArmL ArmR Confirmed CrashSeat FlightSuit Floor GloveL GloveR Helmet07A InertiaReel LapTape LatchL LatchR Pedestal Pocket_07B PressureCoat SeatTag_07A ShoulderBar'.split():
        path='/Game/TWE/Environment/LFT/SM_LFT_01_'+key
        o=AS.load_asset(path);assert isinstance(o,u.StaticMesh)
        b=o.get_bounding_box()
        task=u.AssetExportTask();task.object=o;task.filename=str(d/(key+'.fbx'));task.automated=True;task.prompt=False
        task.replace_identical=True;task.selected=False;task.exporter=u.StaticMeshExporterFBX()
        opt=u.FbxExportOption()
        for k in ('collision','level_of_detail','force_front_x_axis','ascii'):
            opt.set_editor_property(k,False)
        task.options=opt
        ok=u.Exporter.run_asset_export_task(task)
        assert ok,(key,[str(q)for q in task.errors])
        out[key]=dict(box=[xyz(b.min),xyz(b.max)],triangles=o.get_num_triangles(0)if hasattr(o,'get_num_triangles')else None,
                      vertices=o.get_num_vertices(0),size=Path(task.filename).stat().st_size,materials=[str(get(m,'material_slot_name'))for m in get(o,'static_materials')])
    (Q/'Geometry/FBX.json').write_text(json.dumps(out,indent=1),'utf8')
    import b4_survey as s
    return dict(objects=out,survey=s.run())
