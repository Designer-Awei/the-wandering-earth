"""B5 campaign set dressing. Work only on our migrated map and selected campaign instances."""
from b4_contract import *
from berth_rows import ROWS
import ps_b4gate
ASSET='/Game/Polar/Flight/B5/SM_PS_'
def locate(label,actors):
    seen=[a for a in actors if a.get_actor_label()==label]
    assert len(seen)==1,(label,len(seen))
    return seen[0]
def assign(a,new,expected):
    c=a.static_mesh_component
    dest=load(ASSET+new,u.StaticMesh)
    if c.static_mesh!=dest:
        assert c.static_mesh.get_name()==expected,(a,c.static_mesh.get_name())
        a.modify();c.modify()
        c.set_static_mesh(dest)
    return [a.get_actor_label(),c.static_mesh.get_path_name()]
def ascent():
    assert LEVEL.load_level(ASCENT)
    all0=ACTORS.get_all_level_actors()
    tab={a.get_actor_label():a for a in all0}
    player=tab['Seat_07A']
    eye=player.static_mesh_component.get_socket_location('Eye')
    yoke=player.static_mesh_component.get_socket_location('Yoke')
    assert (tab['Bar_07A'].get_actor_location()-yoke).length()<.06
    assert len([a for a in all0 if isinstance(a,u.PlayerStart)])==1
    assert not any(isinstance(a,u.Pawn) for a in all0)
    seats={}
    # Keep the original actors for Sequencer. Only translate the seven displaced seat assemblies.
    for row,y in ROWS.items():
        for lane in 'AB':
            for part in ['Floor','Seat','Bar','SeatTag']:
                label=part+'_'+row+lane
                a=locate(label,all0)
                p=a.get_actor_location()
                dy=y-(19.1 if part=='Bar'else 0.)
                if abs(p.y-dy)>.0001:
                    a.modify()
                    a.set_actor_location(V(p.x,dy,p.z),False,True)
                if part=='Seat':seats[row+lane]=xyz(a.get_actor_location())
    assert (player.static_mesh_component.get_socket_location('Eye')-eye).length()<.001
    rose=tab['WindowRose'].get_actor_location()
    assert (rose-tab['LoosePetal'].get_actor_location()).length()<.01
    # The flower and the animated petal are never moved. Compensate for the new seat row with a narrow base.
    for alias,pos,sz in [('SampleLocker',(58.1,83.7,-3.4),(.211,.197,1.562)),('LockerBase',(58.1,79.7,-.58),(.406,.301,.162))]:
        name='B5_'+alias
        a=tab.get(name)
        if not a:
            a=ACTORS.spawn_actor_from_class(u.StaticMeshActor,V(*pos))
            a.set_actor_label(name);a.set_folder_path('B5 | Campaign')
        c=a.static_mesh_component
        c.set_static_mesh(tab['Floor_07A'].static_mesh_component.static_mesh)
        c.set_collision_profile_name('NoCollision')
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        a.set_actor_scale3d(V(*sz))
    skirt=assign(tab['Bridle'],'B5OuterDeck','SM_LFT_02_Bridle')
    ACTORS.set_selected_level_actors([])
    assert LEVEL.save_current_level()
    return dict(eye=xyz(eye),yoke=xyz(yoke),seats=seats,rose=xyz(rose),skirt=skirt,port=ps_b4gate.run())
def adjacent(i):
    assert LEVEL.load_level(storyworld(i))
    items=ACTORS.get_all_level_actors()
    edits=[assign(locate('PS07_R4_B4_744_Bridle',items),'R4OuterDeck','SM_LFT_02_Bridle')]
    if i==5:
        edits.append(assign(locate('PS07_R4_B4_691_Floor_08B',items),'RiderBase08B','SM_LFT_01_Pedestal'))
    assert LEVEL.save_current_level()
    return edits
def warm():
    b=load(BOX,u.Blueprint)
    instance=cdo(b)
    was={};changed=False
    for t in ['Stratos','Stratum']:
        k='Lift'+t;v=load(RACK+'/Environment/Materials/MI_'+t)
        was[k]=get(instance,k).get_path_name()
        if get(instance,k)!=v:
            b.modify()
            instance.set_editor_property(k,v)
            changed=True
    if changed:save(b)
    return was
def run():
    assert W.name=='B5_Local' and E==W/'PolarShift_R4'
    return dict(ascent=ascent(),approach=adjacent(2),returnCabin=adjacent(5),materialPreloads=warm())
