"""Chapter 2. Cargo dock, crosswalk, service interlocks and elevator gate.
After rebuilding Relay use breach:reinforce to extend the existing level.
Only the original full generator requires a transient copy of LFT.
"""
from journeyset import *
from ps_hoist import HOIST
import rg_layout as layout
import rg_hall,rg_rig

def set_guard(node,j,guard0,unit=None):
    def spot(xy):return V(*xy,91.87)
    xyz0=(*guard0.home,91.87)
    settings=dict(TacticalId=j,SquadNo=guard0.team,
        FirstLook=guard0.delay,Offset=layout.PHASE_OFFSETS[j-1],
        CloseRange=guard0.reach,Force=guard0.force,WarningTime=guard0.cue,
        Period=guard0.gap,StrideRate=guard0.speed,ArmorRating=guard0.strength,
        AdvancePost=spot(guard0.push),SidePost=spot(guard0.flank),
        BracePost=spot(guard0.hide),PaceBias=(j in (2,4,7,8)),InCloseup=(j==1))
    if unit is None:
        unit=guard('Crew_%02d'%j,xyz0,guard0.heading,**settings)
    else:
        scene(unit,xyz0,(0.,0.,guard0.heading))
        props(unit,**settings)
    node.set_editor_property('DockGuard'+str(j),unit)

def actors(s):
    unit0('Unload',HOIST,layout.HOIST)
    unit0('Autolock',HATCH,layout.GATE,180.)
    unit0('Guide',WALK,layout.DOG,0.,TravelCM=1011.,SideCM=-17.,RestAngle=136.,TransitSecs=6.1,OpenOnPhase=1)
    marker('GuideCamera',(-928.,-315.,336.),180.,Roof=462.)
    for j,guard0 in enumerate(layout.ENEMIES,1):
        set_guard(s.node,j,guard0)
    # The guide publishes its ground anchor on every tick, including the movie.

def verify():
    # A valid binding before save does not guarantee it survives map reload.
    actors=list(ACTORS.get_all_level_actors())
    node,=[a for a in actors if a.get_class()==cl(NODE)]
    assert get(node,'Chapter')==2
    assert sum(a.get_class()==cl(FOE) for a in actors)==len(layout.ENEMIES)
    roster=[]
    for i,guard0 in enumerate(layout.ENEMIES,1):
        a=get(node,'DockGuard'+str(i))
        assert a and a.get_class()==cl(FOE) and get(a,'TacticalId')==i
        assert get(a,'SquadNo')==guard0.team and get(a,'InCloseup')==(i==1)
        p=xyz(a.get_actor_location())
        assert all(abs(x-y)<.75 for x,y in zip(guard0.home,p))
        delay=get(a,'FirstLook')
        assert abs(delay-guard0.delay)<.001,(i,delay)
        roster.append(dict(slot=i,team=guard0.team,location=p,first_look=round(delay,3)))
    start=next(a for a in actors if isinstance(a,u.PlayerStart))
    assert all(abs(x-y)<.1 for x,y in zip(layout.START,xyz(start.get_actor_location())))
    return dict(roster=roster,start=xyz(start.get_actor_location()),rooms=layout.ROOMS,
        terminals=layout.TERMINALS,gate=layout.GATE,exit=layout.EXIT,cover=len(list(layout.solids())))

def reinforce():
    # Add only the three new instances. A mismatched slot is a map conflict,
    # never a reason to delete actors or regenerate the designer's set.
    key=storyworld(2)
    assert key=='/Game/Polar/Maps/L_Breach' and E==W/'PolarShift_R4' and W.name=='B5_Horizon'
    assert LEVEL.load_level(key)
    world=EDITOR.get_editor_world()
    assert world.get_path_name().startswith(key+'.')
    existing=list(ACTORS.get_all_level_actors())
    route,=[a for a in existing if a.get_class()==cl(NODE)]
    assert get(route,'Chapter')==2
    roster={}
    for a in existing:
        if a.get_class()!=cl(FOE):continue
        slot=get(a,'TacticalId')
        assert 1<=slot<=len(layout.ENEMIES) and slot not in roster,slot
        assert get(route,'DockGuard'+str(slot))==a,slot
        if slot>7:assert a.get_actor_label()=='PS07_Crew_%02d'%slot
        roster[slot]=a
    assert set(range(1,8))<=roster.keys()
    added=[]
    for j in range(8,len(layout.ENEMIES)+1):
        if j not in roster:
            assert get(route,'DockGuard'+str(j)) is None
            added.append(j)
        set_guard(route,j,layout.ENEMIES[j-1],roster.get(j))
    verify()
    assert u.EditorLoadingAndSavingUtils.save_map(world,key)
    assert LEVEL.load_level(key)
    assert EDITOR.get_editor_world().get_path_name().startswith(key+'.')
    return dict(map=key,added=added,ground=verify())

def run():
    if ARG=='reinforce':return reinforce()
    rig=rg_rig.build_rig()
    s=Set('LFT',2,layout.START)
    a=s.lookup.get('LFT_Environment')
    if a and isinstance(a,u.LevelSequenceActor):
        p=get(a,'playback_settings');props(p,auto_play=False);props(a,playback_settings=p)
    rg_hall.place(s)
    rg_rig.place()
    actors(s)
    out=s.save()
    out['transfer']=rig
    out['ground']=verify()
    out['intact']=fingerprint()
    return out
