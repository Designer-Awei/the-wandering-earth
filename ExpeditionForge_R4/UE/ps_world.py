from sector import *
from sites import *
import ps_stage as infra
def frameworld(space,show=False):
    if space:
        for i,(a,b)in enumerate(ORB_BOUNDS):
            for j,t in enumerate([a,b]):
                dims=[9650.]*3;dims[i]=96.
                coords=[2065.,0.,240.];coords[i]=t+(-48. if j==0 else 48.)
                infra.block('Bound'+str(i)+str(j),coords,dims,False)
        for i,(loc,dims)in enumerate(HULL):
            x,y,z=dims
            if show:infra.block('Unit'+str(i),loc,dims,show)
            else:infra.barrel('Unit'+str(i),loc,(max(x,y)*.975,min(x,y)*.929,z*.929),90. if y>x else 0.)
    else:
        infra.block('Concrete',(2000.,0.,-33.),(5500.,2790.,66.),show)
        for i in [-1,1]:
            infra.block('Wall_X'+str(i),(2000.+2640.*i,0.,480.),(95.,2690.,1180.),show)
            infra.block('Wall_Y'+str(i),(2000.,1300.*i,480.),(5540.,94.,1180.),show)
        infra.block('Panel',(2010.,0.,1030.),(5550.,2730.,110.),show)
        for i,(x,y,h)in enumerate(PADS):infra.block('Pod'+str(i),(x,y,h*.5),(221.,245.,h),show)
def openmap(chosen):
    field=E/'Content'/((chosen[6:])+'.umap')
    if field.exists():
        assert LEVEL.load_level(chosen)
        prev=[a for a in ACTORS.get_all_level_actors()if a.get_actor_label().startswith('PS07_')]
        assert len(prev)>8
        assert ACTORS.destroy_actors(prev)
    else:assert LEVEL.new_level(chosen)
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(chosen+'.')
    props(w.get_world_settings(),default_game_mode=cl(MODE),kill_z=-45700.)
    return w
def run():
    space=ARG.startswith('eva');chosen=EVA if space else CARGO
    w=openmap(chosen)
    infra.actor(u.PlayerStart,'Spawn',START,0.,'00 | Pilot')
    r=infra.actor(cl(NODE),'Route',LINKS[0]if space else FERRY,0.,'01 | Mission')
    props(r,IsVacuum=space)
    frameworld(space,ARG.endswith('test'))
    if space and not ARG.endswith(('test','empty')):
        for j,pt in enumerate(LINKS):
            beacon=infra.actor(cl(LINK),'Address_'+str(j+1),pt,0.,'01 | Mission')
            props(beacon,SequenceID=j)
            infra.block('Signal_guard_'+str(j),pt,(71.,164.,165.),False)
    if not ARG.endswith('empty'):
        for i,(x,y,z,rob,r0,h0,start,rate,d,gap,power)in enumerate(SPACE_CREW if space else DEPOT_CREW):
            enemy=infra.actor(cl(FOE),('Flyer'if rob else 'Crew')+'_%02d'%i,(x,y,z),180.,'02 | Opposition')
            props(enemy,tags=[u.Name('PS_Warden')],Prowler=rob,FirstStage=start,Radius=r0,FloatSpan=h0,Offset=.38+i*1.38,Speed=rate,CloseRange=d,Period=gap,Force=power,WarningTime=.98 if rob else 1.163)
    if not ARG.endswith(('test','empty')):
        import assembly_world
        assembly_world.build(space)
    EDITOR.set_level_viewport_camera_info(V(-375.,-107.,240.),R(yaw=6.,pitch=-1.))
    ACTORS.set_selected_level_actors([])
    assert LEVEL.save_current_level()
    return dict(name=chosen,actors=len(infra.A),air=get(r,'IsVacuum'))

