from ps_stage import *
def place():
    # 32 x 24 metres of continuous deck with dedicated traversal lanes.
    for ix,x in enumerate(range(-400,2600,400)):
        for iy,y in enumerate(range(-1000,1200,400)):
            art('Deck',(x,y,0.),180.*((ix+iy)%2),label='Deck_%02d_%02d'%(ix,iy),group='30 | Deck')
            art('Truss',(x,y,0.),label='Truss_%02d_%02d'%(ix,iy),group='22 | Ceiling')
        if x in (0,400,800,1200,1600,2000):
            for s,name in enumerate(('Jump','Run','Low')):
                y=(-782.,0.,782.)[s]
                art('Line'+name,(x,y,0.),label='Lane_'+name+str(ix),group='31 | Markings')
                if x==0 or (x==2000 and s!=1):
                    art('Tile'+name,(x+86.,y,.24),180. if x else 0.,label='Prompt_'+name+str(ix),group='31 | Markings')
        for a in (-1,1):art('Bulkhead',(x,1200.*a,0.),90.*a,label='Wall_%02d_%d'%(ix,a),group='21 | Pressure hull')
    art('TileBase',(-300.,0.,0.),group='31 | Markings')
    for j,y in enumerate(range(-1000,1200,400)):
        for a in (-1,1):art('Bulkhead',(1000.+1600.*a,y,0.),0. if a>0 else 180.,label='End_%02d_%d'%(j,a),group='21 | Pressure hull')
    for x in (402.,1186.):art('Hurdle',(x,-782.,0.),label='Jump'+str(int(x)),group='41 | Hurdles')
    for x in (514.,1314.):art('Tunnel',(x,782.,0.),label='Duck'+str(int(x)),group='42 | Low passage')
    for j,x in enumerate([-346.,808.,1981.]):
        for k,y in enumerate(range(-1000,1200,400)):art('Rib',(x,y,0.),label='Beam_%d_%d'%(j,k),group='22 | Ceiling')
        for a in (-1,1):
            art('Frame',(x,a*1109.,0.),0. if a>0 else 180.,label='Girder_%d_%d'%(j,a))
            block('Pier_%d_%d'%(j,a),(x,a*1117.,254.),(113.,156.,508.))
    for j,name in enumerate(('West','Run','East')):
        art('Sign'+name,(730.,(j-1)*757.,501.),0.,.93,group='32 | Signs')
        art('Sign'+['NA','Entry','Exit'][j],(2053.,(j-1)*757.,500.),180.,.89,group='32 | Signs')
    for j,x in enumerate((0.,400.,1200.,1600.,2400.)):
        for s in [-1,1]:
            name=['Dock','West','Unit','Volt','Exit'][j] if s<0 else ['Bay','East','SIDE','Wall','Entry'][j]
            art('Sign'+name,(x,1177.*s,230.),90.*s,.87,label='Wallmark_'+name+str(j),group='32 | Signs')
    for i in (-1,1):
        a=0. if i==1 else 180.
        art('Aperture',(1000.+1600.*i,0.,0.),a,label='Airlock'+str(i))
        if i==-1:block('RearLock',(-540.,0.,225.),(130.,643.,497.))
        for s in (-1,1):
            x=-526. if i==-1 else 2526.
            art('Dock',(x,747.*s,0.),a,label='Pad%d%d'%(i,s),group='40 | Maintenance')
            name='Unit' if s<0 else 'Dock'
            art('Sign'+name,(x+24.*i,747.*s,323.),a,1.03,label='ServiceMark_%d_%d'%(i,s),group='32 | Signs')
    # Local original kinetic display assets remain a decorative background.
    for j,(model,x,y,z,rotate,scale) in enumerate([
        ('Arm',-532.,-930.,121.,0.,1.),('Drone',-516.,746.,259.,0.,1.04),
        ('Arm',2530.,938.,121.,180.,1.02),('Drone',2522.,-558.,262.,180.,.96),
        ('Relay',-523.,-575.,121.,0.,1.),('Relay',2525.,558.,121.,180.,1.)]):
        ob=actor(cl('/Game/TWE/Robots/'+model+'/BP_RBT_'+model.upper()+'_01'),'Service_'+model+str(j),(x,y,z),rotate,'40 | Maintenance')
        ob.set_actor_scale3d(V(scale,scale,scale))
        props(ob,PreviewSeconds=.57*j,PlaybackRate=(.54 if model=='Arm'else .65)+.04*j)
        ob.set_actor_enable_collision(False)
        lo,hi=ob.get_actor_bounds(False)
        log('Work bay '+model+' origin '+str(xyz(lo))+' extent '+str(xyz(hi)))

