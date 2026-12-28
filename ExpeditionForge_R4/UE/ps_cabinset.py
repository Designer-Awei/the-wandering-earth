"""Match the pressure vessel across the four *game* levels, without editing the team's master map."""
from journeyset import *
from b4_berth import pos0,HEAD,SOURCE
from berth_rows import *
TAG='PS_B4_SHARED_ROWS'
BAY='26 | 07A · Sapphire'
INSIDE=(*range(597,711),712,728,729,730,731)
SKIN=(*range(733,745),783,786,787,788)
RAILS=range(745,783)
DATA=read(SOURCE)
SOURCE_MAP={int(k.rsplit('_',1)[1]):v for k,v in DATA['actors'].items() if k.startswith('StaticMeshActor_')}
SD={int(k.split('/')[0].rsplit('_',1)[1]):v for k,v in DATA['actual'].items() if k.startswith('StaticMeshActor_')}
def val(i):return SOURCE_MAP[i]['label']
def tag(a):
    a.set_editor_property('tags',[u.Name(TAG)])
    a.set_folder_path(BAY)
    return a
def clear():
    for a in list(ACTORS.get_all_level_actors()):
        if TAG in list(map(str,a.tags)):
            assert a.get_actor_label().startswith('PS07_R4_')
            assert ACTORS.destroy_actor(a)
def loadset(i):
    assert LEVEL.load_level(storyworld(i))
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(BASE+'/')
    return w
def verify(i):
    live=list(ACTORS.get_all_level_actors())
    assert sum(isinstance(a,u.PlayerStart) for a in live)==1
    by={a.get_actor_label():a for a in live}
    seats=[]
    for n in SEATS:
        d=SOURCE_MAP[n]
        label=val(n) if i==3 else 'PS07_R4_B4_'+str(n)+'_'+val(n)
        a=by[label]
        assert not get(a,'hidden') and comp(a).is_visible(),label
        pt=position(n,d)
        dest=pos0(pt)if i==4 else pt
        actual=xyz(a.get_actor_location())
        assert math.dist(dest,actual)<.07,(label,dest,actual)
        assert comp(a).static_mesh.get_path_name()==d['mesh']
        if val(n).startswith('Seat_'):seats.append([val(n),*[round(c,3)for c in actual]])
    assert len(seats)==8
    return seats
def apply(i):
    w=loadset(i)
    if ARG=='check':return {'seats':verify(i)}
    clear()
    flight=i==3;station=i==4;back=i==5
    live=list(ACTORS.get_all_level_actors())
    table={a.get_actor_label():a for a in live}
    masked=[];edited=[];placed=[]
    tosite=pos0 if station else lambda p:p
    if flight:
        # Keep the actor GUIDs, existing seat gimbal, 07A restraint, and every sequence binding.
        bound={k[1]for k in DATA['movie']['bindings']}
        assert all(val(n) not in bound for n in SEATS)
        for n in SEATS:
            d=SOURCE_MAP[n]
            a=table[val(n)];pt=position(n,d)
            assert comp(a).static_mesh.get_path_name()==d['mesh']
            if math.dist(xyz(a.get_actor_location()),pt)>.001:
                a.modify()
                a.set_actor_location(vector3(pt),False,True)
                edited.append(val(n))
    elif not station:
        # The old staged climb had a dummy N6 cradle and two unrelated chairs.
        # Move neither the landing platform nor the reverse trip environment bindings.
        cover={val(n)for n in (*INSIDE,*SKIN)}
        if not back:cover.update(val(n) for n in RAILS)
        cover.update(('Handrail','Washer','N6','Cradle','Shoe_-1','Shoe_1','Sensor','Plug'))
        if back:cover.update(('PS07_CrewSeat','PS07_Seat_0','PS07_Seat_1','PS07_Bolster_0','PS07_Bolster_1'))
        for a in live:
            if a.get_actor_label() not in cover or not isinstance(a,u.StaticMeshActor):continue
            a.modify();comp(a).modify()
            retire(a);comp(a).set_hidden_in_game(True)
            a.set_folder_path('98 | Archived comparison')
            masked.append(a.get_actor_label())
    def put(n,alias='',pt=None,sz=None):
        rec=SOURCE_MAP[n];c=SD[n];r=list(rec['rpy'])
        assert c['visible'] and c['asset']==rec['mesh'],(n,c)
        if station:r[2]+=HEAD
        name='R4_'+(alias or ('B4_'+str(n)+'_'+val(n)))
        solid=back and not alias and n in (*range(597,677),*SEATS,712,728) and rec['profile']=='BlockAll'
        a=tag(module(name,c['asset'].split('.')[0],tosite(pt or position(n,rec)),tuple(r),sz or rec['scale'],solid,BAY))
        cm=comp(a)
        props(cm,cast_shadow=c['cast'])
        assert len(c['slots'])==cm.get_num_materials()
        for ii,k in enumerate(c['slots']):
            if not k:continue
            if not cm.get_material(ii)or cm.get_material(ii).get_path_name()!=k:
                cm.set_material(ii,load(k.split('.')[0]))
            assert cm.get_material(ii).get_path_name()==k
        placed.append(name)
        return a
    if not flight:
        for n in INSIDE:
            if station and n==728:continue # Gasket is part of the existing berth.
            if back and n in (677,678):continue # Moving leaves belong to the reverse ride controller.
            put(n)
        if not station:
            for n in SKIN:put(n)
            if not back:
                for n in (*RAILS,714):put(n)
            else:
                # The reverse environment owns the moving rail bindings. Secondary static carbon stays.
                for n in [760,761,779,780,762,763,781,782]:
                    if val(n) not in table:put(n)
        if not station and not back:
            put(732)
        tag(pin('R4_Ceiling',tosite((-103.,64.,294.)),(.65,.79,1.),78.,537.,28.))
        tag(pin('R4_Aisle',tosite((49.,-116.,251.)),(1.,.715,.467),36.,362.,21.))
    # A freestanding case supports the rose at its original coordinates.
    # LoosePetal's existing sequencer keys still start on the blossom.
    put(679,'SampleLocker',(58.1,83.7,-3.4),(.211,.197,1.562))
    put(679,'LockerBase',(58.1,79.7,-.58),(.406,.301,.162))
    ACTORS.set_selected_level_actors([])
    assert LEVEL.save_current_level()
    loadset(i)
    return dict(seats=verify(i),retired=masked,moved=edited,placed=len(placed))
def run():
    assert DATA['status']=='ok'and DATA['site']=='game'
    maps=(int(ARG),)if ARG.isdigit()else(3,2,4,5)
    return {MAIN[i]:apply(i)for i in maps}
