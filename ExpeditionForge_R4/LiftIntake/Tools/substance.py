from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def adjust(d):
    assert SITE=='stage'
    work=read(H/'Audit/Aliases.json')
    assert LEVEL.load_level(DEST)
    w=EDITOR.get_editor_world();assert path(w).startswith(DEST+'.')
    now={};occupied=set()
    for a in ACT.get_all_level_actors():
        for c in a.get_components_by_class(u.StaticMeshComponent):
            if not c.static_mesh:continue
            p=path(c.static_mesh).split('.')[0]
            if p not in work['slots']:continue
            occupied.add(p)
            overrides=[]
            for it in range(c.get_num_materials()):
                mat=c.get_material(it)
                if mat and path(mat).startswith(LOC+'/'):
                    overrides.append([it,path(mat)])
                    c.set_material(it,mat)
            if overrides:now[a.get_name()+'/'+c.get_name()]=overrides
    d['preservedMeshes']=sorted(occupied)
    d['overrides']=now
    d['absent']=list(set(work['slots'])-occupied)
    assert now,len(occupied)
    stamp('scene overrides '+str(len(now))+' actors on '+str(len(occupied))+' team meshes')
    assert LEVEL.save_current_level()
    for n in ('BP_LFT_CabinHUD','BP_LFT_Mode','BP_LFT_Traveller'):
        b=asset(LOC+'/Gameplay/LFT/'+n)
        assert BL.compile_blueprint(b) and b.status==u.BlueprintStatus.BS_UP_TO_DATE
        exposes(b,d)
        assert A.save_loaded_asset(b,only_if_is_dirty=False)
    seq=asset(LOC+'/Environment/LFT/LS_LFT_Ascent')
    assert A.save_loaded_asset(seq,only_if_is_dirty=False)
    registry(d)
run(adjust)
