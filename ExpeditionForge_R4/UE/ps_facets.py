"""Nanite on dense opaque attachables. Never substitute a translucent pane.
The source mesh and its UV channels remain reusable and full resolution.
"""
from ps_models import *
from journeyset import fingerprint
SELECT='CutBib CutPack Jet Yoke RefFTruss RefFRailL RefFRailR RefFLinkL RefFLinkR RefDFrame RefDDeck RefDRollerA RefDRollerB RefMBridge Ion Cell NavTorus Lux'.split()
def run():
    assert E==(B/'QA/Studio/PolarShift').resolve() or ARG in ('accepted','verify')
    updated=[];paths={};mismatch=[];records=[];switched=set()
    mode=u.MaterialUsage.MATUSAGE_NANITE
    for name in SELECT:
        mesh=load(geo(name),u.StaticMesh)
        build=get(mesh,'nanite_settings').copy();materials=[]
        before=get(build,'enabled')
        if ARG=='verify':
            assert before,name
        # Keep all UV planes and explicit tangents: charts 1-2 are sampled for
        # edge paint, roughness and ambient occlusion.
        for slot in get(mesh,'static_materials'):
            mat=get(slot,'material_interface')
            assert mat and mat.get_path_name().startswith(BASE+'/'),mat
            parent=mat.get_base_material()
            assert 'OPAQUE'in str(get(parent,'blend_mode')),(name,mat)
            path=mat.get_path_name()
            if path not in switched:
                if ARG!='verify':
                    if isinstance(mat,u.MaterialInstanceConstant):
                        TES.set_material_usage_override(mat,mode,True,True)
                        TES.update_material_instance(mat)
                    else:
                        props(parent,used_with_nanite=True)
                        if GPU:TES.recompile_material(parent)
                    save(mat)
                switched.add(path)
            materials.append(mat.get_name())
        if ARG!='verify' and not (before and get(build,'explicit_tangents') and get(build,'normal_precision')==10):
            props(build,enabled=True,explicit_tangents=True,keep_percent_triangles=1.,trim_relative_error=0.,lerp_u_vs=True,
                fallback_relative_error=.613,normal_precision=10)
            props(mesh,nanite_settings=build)
            save(mesh)
        actual=get(mesh,'nanite_settings')
        assert get(actual,'enabled') and get(actual,'explicit_tangents'),name
        records.append(dict(item=name,enabled_before=before,materials=materials,triangles=mesh.get_num_triangles(0)))
    base=read(B/'Data/Environment.json')
    for path,sha in base.items():assert hashlib.sha256((W/'PolarShift_R4/Content'/path).read_bytes()).hexdigest()==sha,path
    return dict(models=records,materials=sorted(switched),source=len(base))

