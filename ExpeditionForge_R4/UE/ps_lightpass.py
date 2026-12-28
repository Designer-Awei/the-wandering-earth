"""Scale the LFT lighting kit to the visible part of the building.
Only edit Polar shooting/game worlds, never the teammate's source.
"""
from journeyset import *
def prepare(actors,mode):
    log0=[]
    for a in actors:
        n=a.get_actor_label()
        if n in ('Sunset','HighSun') or (mode=='hall' and n=='Key_LFT'):
            l=a.get_component_by_class(u.DirectionalLightComponent)
            assert l
            if mode in ('ground','clamped','docked','hall'):
                if get(l,'visible'):
                    l.set_visibility(False)
                log0.append(('off',n))
        if mode in ('docked','hall') and isinstance(a,u.StaticMeshActor)and n.removeprefix('PS07_').startswith('Tread_'):
            c=comp(a)
            if c.static_mesh and c.static_mesh.get_name()=='SM_LFT_01_Tile':
                # Raised grip is a few mm above a solid enclosing deck.
                # It receives shadows, and the deck casts the occluding silhouette.
                c.set_cast_shadow(False)
                log0.append(('deck',n))
        if mode in ('docked','hall','clamped')and not n.startswith('PS07_'):
            if math.dist(xyz(a.get_actor_location()),(-1720.,0.,169.))>8000. and isinstance(a,(u.StaticMeshActor,u.RectLight,u.SpotLight,u.PointLight)):
                # Isolated tower exteriors in a separate light stage, never seen
                # or entered from the closed L_Breach transfer hall.
                retire(a)
                if isinstance(a,(u.RectLight,u.SpotLight,u.PointLight)):a.get_component_by_class(u.LightComponent).set_visibility(False)
                log0.append(('distant',n))
        if mode=='hall' and not n.startswith('PS07_') and isinstance(a,u.StaticMeshActor):
            c=comp(a)
            if c.static_mesh and c.static_mesh.get_name().startswith(('SM_LFT_02_','SM_LFT_03_','SM_ORB_02_')):
                # No tower broadcasts in the sealed freight hold.
                retire(a);log0.append(('outside',n))
    if mode=='hall':
        lab={a.get_actor_label()for a in actors}
        for j,(p,f,col,power) in enumerate([
            ((-2114.,-102.,286.),(-1849.,47.,147.),(.75,.911,1.),251.),
            ((-1682.,109.,276.),(-1390.,221.,154.),(1.,.797,.65),152.),
            ((-1321.,103.,294.),(-1101.,-147.,153.),(.763,.86,1.),123.)]):
            name='Spill_'+str(j)
            if 'PS07_'+name not in lab:light(name,p,f,col,power,138.,55.,481.)
    return log0
def run():
    mode=ARG or 'docked'
    assert mode in ('docked','ground','clamped','hall')
    level=BASE+'/Maps/L_Breach'
    assert LEVEL.load_level(level)
    actors=ACTORS.get_all_level_actors()
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(level+'.')
    rows=prepare(actors,mode)
    assert len([n for j,n in rows if j=='off'])==(3 if mode=='hall'else 2)
    assert u.EditorLoadingAndSavingUtils.save_map(w,level)
    assert LEVEL.load_level(level)
    active=[]
    for a in ACTORS.get_all_level_actors():
        c=a.get_component_by_class(u.LightComponent)
        if c and get(c,'visible') and get(c,'cast_shadows'):active.append(a.get_actor_label())
    return dict(key=level,mode=mode,changed=rows,shadows=active)

