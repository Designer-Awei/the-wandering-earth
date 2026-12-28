"""Augment only our L_Orbit copy. Stable names and an explicit ownership tag
make a rerun safe in an edited world. Never recreate the B4 outer berth."""
from journeyset import *
import bastion_plan as plan
import ps_evasquad
LABEL='PS_Bastion07'
def ours(o):return LABEL in [str(n)for n in get(o,'tags')]
def place():
    old=ACTORS.get_all_level_actors()
    for a in old:
        if ours(a):assert ACTORS.destroy_actor(a)
    moved=[]
    for a in ACTORS.get_all_level_actors():
        if a.get_actor_label()=='PV_00':
            src,ang=pose(a)
            assert math.dist(src,plan.MOUNT)<142. or math.dist(src,(1370.,1301.,-43.))<1.,src
            if src[2]>400.:
                scene(a,(1370.,1301.,-43.),(ang[0],ang[1],ang[2]+53.))
            moved.append([src,ang,*pose(a)])
    assert len(moved)==1,moved
    before={a.get_path_name()for a in ACTORS.get_all_level_actors()}
    arm=art('RVBSSaddle',plan.MOUNT,label='StationRing')
    unit0('Battery07',plan.BS,plan.MOUNT)
    for i,spawn in enumerate(plan.CAPTURES,1):unit0('Vanguard_'+str(i),plan.FRIGATE,spawn,180.,Order=i)
    block('Footing',(1370.,1044.,776.),(396.,497.,346.))
    pin('PilotLadder',(898.,754.,923.),(.99,.48,.176),67.,442.,21.)
    pin('ReadyFace',(1140.,1048.,1350.),(.46,.703,1.),36.,316.,17.)
    light('ColdRail',(1062.,163.,1755.),(1524.,1006.,905.),(.461,.679,1.),1337.,712.,223.,1914.)
    soldiers=ps_evasquad.group()
    names=[]
    for a in ACTORS.get_all_level_actors():
        if a.get_path_name()in before:continue
        props(a,tags=list(get(a,'tags'))+[u.Name(LABEL)])
        a.set_folder_path('04 | Bastion 07')
        names.append(a.get_actor_label())
    assert len(names)==soldiers+8 and soldiers==16,(soldiers,names)
    return dict(soldiers=soldiers,actors=names,relocated=moved,location=plan.MOUNT,retained=len(before))
def run():
    assert E==B/'Bastion/Stage/PolarShift_R4'
    assert LEVEL.load_level(storyworld(4))
    result=place()
    assert LEVEL.save_current_level()
    return result
