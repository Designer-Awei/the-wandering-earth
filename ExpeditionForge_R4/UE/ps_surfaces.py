"""Persist usage permutations in Polar, retain the original TWE map, meshes and materials byte for byte."""
from core import *
from locations import NAMES,dest
from collections import Counter
def run():
    report=read(B/'Data/NaniteReports.json')
    extra='/Game/TWE/Environment/Materials/MI_Groove'
    keys=sorted(set(report)|{extra});prefix=BASE+'/Environment/Baked'
    def duplicate(path):
        where=prefix+'/'+path.rsplit('/',1)[-1]
        assert where.startswith(BASE+'/Environment/Baked/M')
        obj=load(where)if AS.does_asset_exist(where)else AS.duplicate_asset(path,where)
        assert obj
        return obj
    main={};by_parent={};presets={};mapping={};inspected={}
    for path in keys:
        inst=load(path,u.MaterialInstanceConstant)
        top=get(inst,'parent')
        assert isinstance(top,u.Material),(path,top)
        parent=top.get_path_name().split('.')[0];by_parent[path]=parent
        assert parent.startswith('/Game/TWE/Environment/Materials/M_')
        field='used_with_nanite'if path!=extra else 'used_with_instanced_static_meshes'
        main.setdefault(parent,set()).add(field)
        inspected.setdefault(parent,{})[field]=bool(get(top,field))
    if ARG=='list':return inspected
    for path,fields in main.items():
        master=duplicate(path)
        for field in fields:props(master,**{field:True})
        save(master);presets[path]=master
    for path in keys:
        inst=duplicate(path);base=presets[by_parent[path]]
        u.MaterialEditingLibrary.set_material_instance_parent(inst,base)
        assert get(inst,'parent')==base
        mapping[path]=save(inst)
    newnames={a.get_path_name().split('.')[0]:k for k,a in mapping.items()}
    counts={}
    for name in NAMES:
        assert LEVEL.load_level(dest(name))
        assert EDITOR.get_editor_world().get_path_name().split('.')[0]==dest(name)
        tally=Counter();keep=Counter()
        for actor in ACTORS.get_all_level_actors():
            for c in actor.get_components_by_class(u.MeshComponent):
                for i in range(c.get_num_materials()):
                    prev=c.get_material(i)
                    if not prev:continue
                    path=prev.get_path_name().split('.')[0]
                    if path in mapping:
                        c.modify();c.set_material(i,mapping[path]);assert c.get_material(i)==mapping[path]
                        tally[path]+=1
                    elif path in newnames:keep[newnames[path]]+=1
        if sum(tally.values()):assert LEVEL.save_current_level()
        counts[name]=dict(overrides=dict(tally),existing=dict(keep))
        log('Surface overrides '+name+' '+str((sum(tally.values()),sum(keep.values()))))
    original=read(B/'Data/Environment.json')
    assert len(original)>=667
    for name,c in original.items():assert hashlib.sha256((E/'Content'/name).read_bytes()).hexdigest()==c,name
    return dict(instances=by_parent,usage={k:sorted(v)for k,v in main.items()},counts=counts,source_hashes=len(original))
