"""The three removable banks are independent of the one numeric magazine register."""
from rv_fx import *
from story import ramp
import gun_schema as kit, bastion_plan as plan
V=me('Voltage');L=me('Elapsed');R=me('Remaining');N=me('Spent')
def setup(bp):
    # Index existing metal bezels, tilt 19.5 degrees in local pitch frame.
    a=math.radians(19.5)
    for i in range(plan.LIMIT):
        tx=-8.446;tz=6.70+i*1.763
        loc=u.Vector(-103.5+math.cos(a)*tx+math.sin(a)*tz,-27.,193.-math.sin(a)*tx+math.cos(a)*tz)
        c=sub(bp,'Witness'+str(i),u.StaticMeshComponent,'Cockpit')
        c.set_static_mesh(load(kit.MESHES['BGReady']))
        nocollide(c);c.set_mobility(u.ComponentMobility.MOVABLE)
        props(c,relative_location=loc,relative_scale3d=u.Vector(.174,.395,.176),cast_shadow=False,cast_hidden_shadow=False,
              visible_in_ray_tracing=False,affect_distance_field_lighting=False,hidden_in_game=False,
              can_ever_affect_navigation=False,receives_decals=False)
def start():
    # Preserve component names and attachments in existing maps. The port strip
    # behind the glove was a second copy of Remaining. Its bezel now stays dark.
    return [*(visible('Witness'+str(j),False) for j in range(plan.LIMIT)),
            *(visible('Ready'+str(j+1),True)for j in range(len(kit.CELLS)))]
def cycle():
    parts=[]
    for n,coord in enumerate(kit.CELLS):
        # Banks I-II-III make contact in order. They withdraw after the pulse and
        # re-seat during cycling, independent of the number of rounds fired.
        key='Ready'+str(n+1);q='bank'+str(n)
        draw='travel'+str(n);lag=.067*n
        parts += [bind(q,ramp(V,.026+n*.301,.159+n*.301)),
            bind(draw,mul(ramp(L,.233+lag,.55+lag),minus(1.,ramp(L,1.354+lag,2.433+lag)),select(gt(N,0)))),
            move('Cell'+str(n+1),plus(vector(*coord),scale(vector(*kit.CELL_TRAVEL),draw))),
            tint(key,cvec(gt(R,0),cvec(gt(q,.56),vector(.593,.895,1.),vector(.064,.217,.325)),vector(.687,.103,.018))),
            mat(key,'Power',mul(choose(gt(R,0),plus(.719,mul(q,6.035)),.46),minus(1.,mul(.929,draw))))]
    return parts
