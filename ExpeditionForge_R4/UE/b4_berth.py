"""Station-side mooring for the flight just completed.
Use the actual 07A vehicle exterior and all its per-component material
overrides. Preserve the receiving ORB map and its dawn lighting. No source
sky dome, NPCs, running engines, camera, sequence or player is spawned here.
"""
from journeyset import *
from rv_plan import CABLE
from collections import Counter
SOURCE=B/'LiftIntake/Proof/AdaptLens.json'
RACK='25 | B4 · Orbital berth'
REMOVE={'PS07_Lift07_OrbitalCabin','PS07_Tether_A','PS07_Tether_Guys','PS07_Ribbon','PS07_LiftHull','PS07_Clamp'}
# Supplier alignment is relative to the car. Heading determined by the
# existing gantry, so the aft bridge points back to the station.
HEAD=math.degrees(math.atan2(CABLE[1]+3008.,CABLE[0]-2072.))
DECK=79.
def pos0(p):
    x,y,z=p
    t=math.radians(HEAD);a,b=math.cos(t),math.sin(t)
    return (CABLE[0]+a*(x+68.)-b*y,CABLE[1]+b*(x+68.)+a*y,z+DECK)
def fit():
    stock=read(SOURCE)
    assert stock['site']=='game'and stock['status']=='ok'
    settled=read(B/'LiftIntake/Proof/AtRest.json')['settled']
    all0=ACTORS.get_all_level_actors()
    pre=[a for a in all0 if 'PS_B4_MOORING'in [str(k)for k in a.tags]]
    if pre:
        # Only regenerated links placed by this exact step are ever replaced.
        assert all(str(a.get_actor_label()).startswith('PS07_Moor_')for a in pre)
        for a in pre:assert ACTORS.destroy_actor(a)
    before=[a for a in ACTORS.get_all_level_actors()if a.get_actor_label()in REMOVE]
    assert {v.get_actor_label()for v in before}==REMOVE
    for a in before:
        retire(a)
        a.set_folder_path('98 | Archived comparison')
    def tag(a,k):
        a.set_folder_path(RACK)
        a.set_editor_property('tags',[u.Name('PS_B4_MOORING'),u.Name('ORB_B4_'+str(k))])
        return a
    def solid(tag0,loc,size):
        t=block('Moor_'+tag0,pos0(loc),size)
        t.set_actor_rotation(R(roll=0.,pitch=0.,yaw=HEAD),False)
        return tag(t,tag0)
    pieces=[];materials=0
    def part(i,pt=None):
        nonlocal materials
        n='StaticMeshActor_'+str(i)
        data=stock['actors'][n]
        cm=next(v for k,v in stock['actual'].items()if k.startswith(n+'/'))
        assert cm['visible']and cm['asset']==data['mesh']
        runtime=settled[n]
        assert runtime['label']==data['label'] and not runtime['hidden']
        r=list(runtime['rpy']);r[2]+=HEAD
        key='Moor_'+str(i)+'_'+data['label']
        obj=tag(module(key,cm['asset'].split('.')[0],pos0(pt or runtime['xyz']),tuple(r),runtime['scale'],False,RACK),i)
        c=comp(obj)
        props(c,cast_shadow=cm['cast'])
        assert len(cm['slots'])==c.get_num_materials()
        for j,k in enumerate(cm['slots']):
            if not k:continue
            if not c.get_material(j)or c.get_material(j).get_path_name()!=k:
                c.set_material(j,load(k.split('.')[0]))
            assert c.get_material(j).get_path_name()==k
            materials+=1
        pieces.append(data['label'])
        return obj
    # The 1:1 pressure hull, individual shoes, 8 nozzles (cold), side
    # windows and enclosed docking bridge. Keep only mechanical pieces.
    for i in [*range(420,433),728,*range(733,745),783,786,787,788]:
        part(i)
    # The approach is short enough to see the individual magnet gaps.
    # Retain the original continuous carbon runs behind each set of shoes.
    for i in [*range(745,762),*range(764,781)]:part(i)
    # Hull, radiators, and rail pairs each get independent contact. Leave
    # the open spaces above the roof and below the cradle flyable.
    solid('Body',(-68.,0.,190.),(978.,1494.,981.))
    solid('Shield',(-68.,0.,663.),(899.,1309.,69.))
    solid('Underside',(-68.,0.,-325.),(864.,1284.,147.))
    solid('Link',(-916.,0.,183.),(745.,391.,378.))
    # Seal the B4 transfer tube to the real rear door of the ORB corridor
    # using the same rib sections as the receiving world. Use each mesh's
    # measured pivot; the station is not centred on the imported meshes.
    p=V(-4040.,-148.,177.);q0=vector3(pos0((-1275.,0.,195.)))
    length=(q0-p).length()
    direction=(q0-p)*(1./length)
    turn=u.MathLibrary.find_look_at_rotation(p,q0)
    yaw=math.radians(turn.yaw);pit=math.radians(turn.pitch)
    vertical=V(-math.sin(pit)*math.cos(yaw),-math.sin(pit)*math.sin(yaw),math.cos(pit))
    rot0=(turn.roll,turn.pitch,turn.yaw)
    def tunnel(j,dist,key,pivot,scx,rad):
        nonlocal materials
        root=p+direction*(dist-pivot*scx)-vertical*(rad*177.)
        tag0='Link'+str(j)+key
        obj=tag(module('Moor_'+tag0,path('ORB',key),xyz(root),rot0,(scx,rad,rad),False,RACK),tag0)
        materials+=comp(obj).get_num_materials()
        pieces.append(tag0)
    count=13
    for i in range(count):
        tunnel(i,(i+.5)*length/count,'Neck',-1186.,(length/count+10.)/642.,.728)
        if i in [0,3,6,9,12]:tunnel(i,(i+.11)*length/count,'Collar',0.,.65,.788)
    # Avoid closing off the live spawn tube. The first 10 metres are
    # inside the receiving habitat's own envelope.
    safe=1263.
    start=p+direction*safe
    body=tag(block('Moor_Bridge',xyz((q0+start)*.5),(length-safe,372.,372.)),'Corridor')
    body.set_actor_rotation(turn,False)
    for side in (-1,1):
        solid('Deck'+str(side),(-68.,side*1017.,350.),(871.,466.,644.))
        for j in [-1,1]:
            solid('Pod'+str(side)+'_'+str(j),(-68.+j*410.,side*1245.,359.),(351.,227.,682.))
            solid('Wire'+str(side)+'_'+str(j),(-68.+j*422.,side*953.,0.),(88.,91.,16798.))
    # Four support cables surround, but do not obscure, the firefight.
    for i in (762,763,781,782):
        a=part(i)
        # Stay meshes are a sparse ray of strands. Use a narrow safety
        # surface following the actual strand centre, not its offset pivot.
        mid,extent=a.get_actor_bounds(False,False)
        h=block('Moor_Stay_'+str(i),xyz(mid),(max(12.,extent.x*1.3),max(12.,extent.y*1.24),16798.))
        tag(h,'Stay'+str(i))
    # Warm light on the white outer skin, blue-white return from the ring.
    for j,(p,t,c,w,dx,dy,radius)in enumerate([
      ((-1512.,-975.,1206.),(-134.,-531.,349.),(1.,.724,.491),3649.,760.,431.,2375.),
      ((615.,1160.,1249.),(45.,81.,263.),(.499,.72,1.),5438.,784.,570.,2276.)]):
        tag(light('Moor_Crown'+str(j),pos0(p),pos0(t),c,w,dx,dy,radius),'Lamp'+str(j))
    return dict(archived=len(before),spawned=len(pieces),slots=materials,azimuth=HEAD,center=CABLE,car=pieces)

