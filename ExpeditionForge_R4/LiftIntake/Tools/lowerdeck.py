from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
"""Local flight hardware variants. No FBX import, no change to the supplied static meshes or to actor GUIDs."""
ASSET='/Game/Polar/Flight/B5/'
old='/Game/Polar/B4/Environment/LFT/SM_LFT_02_Bridle'
source=LOC+'/Environment/LFT/SM_LFT_02_Bridle'
seat='/Game/Polar/B4'+'/Environment/LFT/SM_LFT_01_Pedestal'
def cut(d,src,new,fold=False):
    to=ASSET+'SM_PS_'+new
    origin=asset(src)
    dm=u.DynamicMesh()
    api=u.GeometryScript_AssetUtils
    readfn=next(getattr(api,k)for k in dir(api)if k.startswith('copy_mesh_from_static_mesh')and k.endswith('2'))
    writefn=api.copy_mesh_to_static_mesh
    d['signatures']=[x.__doc__.splitlines()[0]for x in [readfn,writefn]]
    d[new]=r=dict(source=src,path=to,sourceMaterials=[path(origin.get_material(i))for i in range(len(get(origin,'static_materials')))])
    v,code=readfn(origin,dm,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD(),False)
    assert 'success'in str(code).lower(),code
    count=r['input']=dm.get_triangle_count()
    if fold:
        # Passenger 08B rests both boots on the floor rather than on the flight stirrups.
        # Retract the paired stirrup assembly into the base. Keep rails, trunnions, and their bolts.
        moved=0
        for i in range(dm.get_vertex_count()):
            p,ok=dm.get_vertex_position(i)
            assert ok
            if p.y>21. and abs(p.x)<25.7 and p.z<39.:
                y=21.+.078*(p.y-21.)
                _,ok=dm.set_vertex_position(i,V(p.x,y,p.z),True)
                assert ok
                moved+=1
        r['stowed']=moved
        assert moved>20
    else:
        # Drop only the part of the heat shield inside the pressurised hull.
        # Opening: x -536..360, y -657..657, top at -18 cm below the visible deck.
        assert count>50000,count
        punch=u.DynamicMesh()
        opts=u.GeometryScriptMeshBooleanOptions()
        opts.set_editor_property('fill_holes',False)
        punch.append_box(u.GeometryScriptPrimitiveOptions(),u.Transform(location=V(-88.,0.,-18.)),896.,1314.,110.)
        dm.apply_mesh_boolean(u.Transform(),punch,u.Transform(),u.GeometryScriptBooleanOperation.SUBTRACT,opts)
    r['triangles']=dm.get_triangle_count()
    assert r['triangles']>=count*.975 and (fold or r['triangles']!=count),r
    clone=asset(to)if A.does_asset_exist(to)else A.duplicate_asset(src,to)
    assert path(clone).split('.')[0]==to
    opt=u.GeometryScriptCopyMeshToAssetOptions()
    for k,v in [('replace_materials',False),('enable_recompute_tangents',True),('emit_transaction',False)]:opt.set_editor_property(k,v)
    result=writefn(dm,clone,opt,u.GeometryScriptMeshWriteLOD())
    assert 'success' in str(result).lower(),result
    assert r['sourceMaterials']==[path(clone.get_material(i))for i in range(len(get(clone,'static_materials')))]
    assert A.save_loaded_asset(clone,only_if_is_dirty=False)
    r['bounds']=str(clone.get_bounding_box())
    stamp('Baked '+new+' '+str(count)+' -> '+str(r['triangles']))
def modify(d):
    assert SITE=='game' and W.name=='B5_Local'
    for p,f,fold in [(source,'B5OuterDeck',False),(old,'R4OuterDeck',False),(seat,'RiderBase08B',True)]:
        if ARGS and ARGS!=f:continue
        cut(d,p,f,fold)
        dump(OUT,d)
run(modify)
