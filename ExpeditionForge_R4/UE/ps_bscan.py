from sector import *
from ps_models import *
def run():
    assert LEVEL.load_level(storyworld(4))
    items={}; hardware={}
    for o in ACTORS.get_all_level_actors():
        a,z=o.get_actor_bounds(False)
        if a.x+z.x<100. or a.x-z.x>4000. or a.y+z.y<-320. or a.y-z.y>3300. or a.z+z.z<-1500. or a.z-z.z>1400.:continue
        c,v=o.get_actor_bounds(True)
        items[o.get_actor_label()]=[o.get_class().get_name(),*[list(map(round,xyz(q))) for q in (o.get_actor_location(),a,z,c,v)]]
    for o in AS.list_assets(MODELS,recursive=False):
        if 'SM_PS_RV' not in o:continue
        path=o.split('.')[0];obj=load(path);bd=obj.get_bounds()
        hardware[obj.get_name()]=[list(map(round,xyz(bd.origin))),list(map(round,xyz(bd.box_extent))),[str(get(i,'material_slot_name'))for i in get(obj,'static_materials')]]
    return dict(items=items,hardware=hardware)
