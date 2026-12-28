"""One attached station in playing space. No remote staging grids are needed in L_ORB."""
from ue_levels import *
# A fused pressure spine runs aft from the E3 service hatch. One metre = 100 cm.
HUB=(-34.0,0.,1.77)
def cabin_materials(actors):
    cache={}
    for a in actors:
        c=a.static_mesh_component
        for i,material in enumerate(c.get_materials()):
            if not material:continue
            n=material.get_name().removeprefix('MI_')
            if n not in cache:cache[n]=load(MAT+'/MI_Cabin'+n)
            if cache[n]:c.set_material(i,cache[n])
def berth(s):
    for x in s.data['ORB-02']['instances']:
        if x.get('zone')!='Wheel':continue
        if x['key']=='Rigging':continue   # flight rig, stowed while the observation deck is in use
        parent=s.actors[x['parent']] if x['parent'] else None
        q=x['q'] if parent else (.707106781,0.,.707106781,0.)
        slot='Hub' if not parent or x['parent']=='SpinKeel' else 'Collector' if x['parent']=='Spin_Collector' else 'Habitat'
        deck=s.part('ORB-02',x['key'],p=x['p'] if parent else HUB,q=q,scale=x['s'],move=True,label=x['label'],folder='28_Bearing/'+slot,parent=parent,shade=x.get('shade',True),collide=False)
        # At high radius the shadow of hundreds of individual 20 mm rails is subpixel.
        if x['key'] in ('WebSpoke','Peripheral','Umbilical'):
            deck.static_mesh_component.set_cast_shadow(False)
    for i in (-1,1):
        s.lamp('MooringLamp_'+str(i),(-15.7,i*4.413,4.72),(.679,.797,1.),183.,16.51,(-9.56,i*2.617,1.027),42.,.481,False)
    s.lamp('ShaftWash',(-5.47,-4.021,5.751),(.903,.899,1.),491.,34.91,(-19.,-3.,3.4),37.,.921,True)
    s.lamp('Sealed',(-7.014,.386,2.871),(.675,.822,1.),39.,3.73,(-8.383,0,1.779),54.,.291,True)
    s.lamp('Galley',(-6.744,1.113,.692),(1.,.546,.216),6.3,2.93,(-7.99,.061,1.52),54.,.09,False)
    for side in (-1,1):
        for j in range(3):
            x=-3.64-j*1.946
            s.lamp('RackWash_'+str(side)+'_'+str(j),(x-.229,1.131*side,2.766),(.732,.839,1.) if side==-1 else (1.,.871,.711),8.49 if j!=1 else 4.61,2.39,(x+.17,1.699*side,1.358),61.,.208,False)
    # No postprocess override, lens shift, dolly or roll on these checks.
    checks=[
        ('Spawn',(-3.207,.561,1.72),(4.478,-.179,1.72),90),
        ('Unseal',(-1.255,.773,1.697),(10.72,.773,1.689),90),
        ('RailLeft',(4.2,1.033,1.762),(54.,1.033,1.762),86),
        ('RailRight',(4.2,-1.05,1.762),(54.,-1.05,1.762),86),
        ('FromHand',(-1.871,.906,1.735),(-.916,1.608,2.062),76),
        ('OverShoulder',(5.393,-1.461,2.529),(-21.409,-8.352,4.815),91),
        ('Inspect',(1.57,-.624,1.762),(1.111,-2.253,1.743),76),
        ('Spinward',(8.136,-2.186,2.771),(-12.,-52.136,16.3),89),
        ('Coreward',(8.71,-1.657,2.61),(-32.79,-2.023,1.761),92),
        ('Home',(13.086,-2.892,3.7),(-14.95,-10.59,2.14),89),
        ('Underwing',(8.112,-1.183,1.653),(13.188,-8.673,7.122),93),
        ('DriftEnd',(9.10,-1.18,1.56),(58.9,-1.18,1.56),86),
        ('SideGate',(-2.943,-.457,1.735),(-1.996,-2.381,1.651),83),
        ('Shoulder',(-3.207,.524,1.752),(-6.211,1.097,1.804),91),
        ('Latch',(-1.944,-.894,1.59),(-1.066,-1.633,1.693),74),
        ('Cabinet',(-5.693,-.644,1.721),(-5.861,1.51,1.664),78),
        ('Stowage',(-3.581,-.51,1.717),(-3.917,1.61,1.633),72),
        ('Vestibule',(-6.791,-.214,1.71),(-8.571,.053,1.811),87),
        ('Walkback',(-7.53,-.37,1.76),(.512,.1,1.739),90)]
    for name,p,t,f in checks:s.camera(name,p,t,f)
