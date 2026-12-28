"""LFT assembly. X points through the observation window."""
from ue_levels import *
def port(s):
    # One port at the car's own origin. Move District along -Z, leave the
    # through-running strands fixed at their periodic origin (see endpoints).
    from layout_wheel import area,add,light_group,optical_stack
    stage='54_Coast/'
    assets=[x for x in s.data['LFT-02']['instances'] if x.get('zone')=='LiftPort']
    for x in sorted(assets,key=lambda k:k['key']!='District'):
        fixed=x['key'] in ('Suspension','District')
        parent=s.actors[x['parent']] if x['parent'] else None if fixed else s.actors['District']
        row='Departure' if x['label'] in ('Surveyor','Streamers') else 'Wharf' if x['key'] in ('Mooring','LiftHouse','Outreach','District','Pier') else 'Tower'
        a=s.part('LFT-02',x['key'],p=x['p'],q=x['q'],scale=x['s'],move=True,label=x['label'],folder=stage+row,parent=parent,shade=x.get('shade',True),collide=False)
        if not fixed:a.static_mesh_component.set_cull_distance(397000.)
        a.static_mesh_component.set_editor_property('lighting_channels',light_group(1))
        if x['key']=='Vortices':a.static_mesh_component.set_editor_property('translucency_sort_priority',-2)
    area('Sunset',ZERO,(1.,-.061,.189),6.831,(1.,.614,.325),1,True,.561)
    area('CloudGlow',ZERO,(-.639,-.391,.541),1.46,(.818,.671,.674),1,False)
    area('PortSun',ZERO,(.173,.879,.529),2.306,(1.,.781,.469),1,False,.4)
    for key,p,t,energy in [('Quay',(663.,-181.,-11.),(829.,-328.,-169.),1191881.),('Ferry',(300.,-12.,13.),(268.,17.,-8.),46681.)]:
        a=s.lamp('Sun_'+key,p,(1.,.651,.286),energy,468.,t,31.,2.971,False,parent=s.actors['District'])
        a.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))
    for k,p,t,h,r in [
        ('Departure',(11.6,.279,2.11),(111.6,7.831,-19.4),52.,-28.3),
        ('Ring',(87.,66.,16.),(466.,169.,-91.),57.,-3.),
        ('Harbour',(134.,-21.,-12.),(467.,-13.,-34.),51.,-2.),
        ('Wharf',(407.,-108.,-94.),(743.,-311.,-196.),57.,-1.5),
        ('Backbone',(418.,98.,-147.),(478.,171.,-171.),58.,5.),
        ('Inspection',(3.817,.264,2.04),(100.,1.,-11.),85.,0.)]:
        c=s.camera(k,p,t,h,r)
        if k=='Departure':optical_stack(c,'Afterglow')
def layout(s):
    port(s)
    from layout_launch import layout_launch,band,upper,distant
    layout_launch(s)
    upper(s)
    distant(s)
    body=s.asset('LFT-01',folder='20_Environment/PressureHull')
    if 'LFT-02' in s.data:s.asset('LFT-02',folder='25_Launch/Shaft')
    band(s)
    if 'LFT-03' in s.data:
        sky=s.asset('LFT-03',folder='15_Atmosphere')
        for key,a in sky.items():
            if key=='Cumulus' or key.startswith('Bank_'):
                a.static_mesh_component.set_editor_property('translucency_sort_priority',-5 if key=='Cumulus' else -4)
    drone=s.asset('LFT-04',folder='30_Inspection')
    # The saved level opens at exactly the first frame of the ascent.
    # Keep the .blend in its extended service pose for socket inspection.
    drone['N6'].root_component.set_relative_location(vec((1.451,-1.417,.831)),False,True)
    drone['Plug'].root_component.set_relative_rotation(ROTS(roll=37.6),False,True)
    for sign in (-1,1):
        drone[f'Shoe_{sign}'].root_component.set_relative_location(vec((1.451,-1.417+sign*1.181,.398)),False,True)
    s.asset('LFT-08',folder='35_Fault')
    from ue_transit_lens import mount
    mount(s.post(.126,.613,.313,.854))
    s.sun((-6.62,-177.13,0),4.719,(1.,.649,.331),1.404)
    a=s.sky(.491,(.469,.719,1.))
    a.get_component_by_class(u.SkyLightComponent).set_editor_properties(dict(source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=load(TEX+'/T_PH_Snowfield')))
    for d in (-1,1):
        for j,x in enumerate((-3.,-.316,1.776)):
            s.lamp('LED_'+str(d)+'_'+str(j),(x,3.03*d,4.81),(.697,.828,1.),252,7.9,(x+.656,2.104*d,.38),54,.404,False)
        for rank in range(2):
            z=.46+4.361*rank
            h=-1 if rank else 1
            for i in (-1,1):
                x=-.514+1.377*i
                s.lamp(f'Gland_{d}_{rank}_{i}',(x,d*6.937,z+h*.771),(.741,.881,1.),
                       97.,3.61,(-.514+i*.717,d*7.431,z-.08*h),59.,.177,False,scatter=0.)
            s.lamp(f'Clamp_{d}_{rank}',(-.514,d*7.746,z+.897*h),(1.,.411,.149),13.,1.95,
                   (-.514,d*8.338,z-.136*h),53.,.163,False,scatter=0.)
        s.lamp('Hazard_'+str(d),(1.659,d*4.07,4.349),(1.,.131,.026),0.,3.89,soft=.311)
        s.lamp('Door_'+str(d),(-3.574,d*1.717,2.217),(1.,.481,.117),18,2.74,soft=.21)
        s.lamp('Glass_'+str(d),(2.403,d*1.893,2.181),(.377,.644,1.),114,6.714,(-2.14,d*2.913,1.341),61,.81)
    s.lamp('LockIndicator',(1.122,-1.371,.486),(1.,.091,.026),0.,2.56,soft=.22)
    s.lamp('Inspect',(1.51,-.691,4.363),(1.,.708,.469),69,4.72,(1.,-1.379,.317),34,.203)
    s.lamp('Rail',(1.271,2.511,2.379),(1.,.527,.245),26.73,2.783,soft=.276)
    s.lamp('Return',(-1.282,-1.232,2.703),(.621,.723,1.),22,5.6,(1.107,-1.08,2.203),49,.41)
    s.lamp('Threshold',(2.332,2.014,3.642),(1.,.719,.413),111.,9.47,(-1.927,-1.267,.616),43,.734,True)
    s.lamp('Inlet',(1.481,1.263,1.31),(.57,.711,1.),21.26,3.071,(1.311,-1.497,1.429),49.,.41,False)
    s.lamp('Cabinet',(-1.8,-2.281,3.682),(.883,.743,.572),116.72,5.61,(.334,-5.6,2.39),66.,.556,False)
    s.lamp('Deck',(0.,.118,3.891),(.73,.81,1.),171,6.78,(-3.761,0,1.028),69,.43,False)
    s.lamp('Canopy',(-.837,1.672,4.268),(.33,.638,1.),73,5.674,soft=.716)
    s.lamp('Reflected',(-2.243,-2.879,2.677),(1.,.42,.13),42,4.75,soft=.736)
    s.start((.169,2.971,1.56),(2.922,-.546,1.269),(.823,-1.18,2.682),(1.451,-1.417,.831),
            eye=(-1.784,1.116,1.749),look=(3.273,.167,1.619))
    s.camera('Ingress',(-1.784,1.116,1.749),(3.273,.167,1.619),90.)
    spawn(u.TargetPoint,'LFT_CatchCenter','00_Handoff',(.406,-1.182,2.386),aim((.406,-1.182,2.386),(.823,-1.183,2.682)),('ENV_Anchor','LFT_CatchCenter'))
    s.camera('Palm',(.169,2.971,1.56),(2.922,-.546,1.269),96)
    s.camera('Fly',(-.138,.892,2.179),(2.661,-.974,2.024),98)
    s.camera('Coast',(-2.122,1.721,2.051),(3.164,.441,1.692),82)
    s.camera('Beyond',(1.137,.957,2.227),(151.,14.28,-21.638),71)
    s.camera('Down',(2.431,1.064,1.863),(31.,1.07,-28.1),83)
    s.camera('LiftOff',(2.447,7.308,2.141),(-.349,7.209,4.781),72.)
    s.camera('Pack',(-2.491,-9.21,5.891),(-1.071,-7.21,4.781),67.)
    s.camera('Pins',(-2.936,6.907,.922),(-1.189,6.879,.514),71.)
    s.camera('Seat',(-1.6,1.461,1.624),(1.724,.214,1.903),92)
    s.camera('DeckMark',(.317,2.131,1.364),(1.142,1.983,.658),64)
    s.camera('Ready',(.406,-1.182,2.386),(1.451,-1.183,2.612),92.)
    s.camera('Window',(-3.373,.348,2.449),(1.251,.124,2.123),91,-1.35)
    s.camera('Horizon',(-2.681,-.47,2.613),(1.032,-.39,2.229),96,1.721)
    s.camera('Rendezvous',(-1.44,1.734,2.128),(1.81,.187,1.972),93,-4.)
    s.camera('Transit',(-3.643,1.47,2.736),(1.844,-.24,1.923),91,3.94)
    s.camera('Bridge',(-3.903,1.814,1.68),(.887,-.263,2.367),85,-3.7)
    s.camera('Release',(-.548,3.168,1.514),(1.455,.748,1.937),90,-6.13)
    s.camera('Readout',(.984,.807,.643),(1.974,.886,.364),64.)
    s.camera('Grip',(.158,2.637,1.717),(1.291,1.817,1.479),99,5.1)
    s.camera('Catch',(-.788,.632,1.628),(1.55,-1.374,2.113),68,8.3)
    s.camera('N6',(-.659,-2.368,2.31),(1.327,-1.063,2.397),65,-4.41)
    s.camera('Slot',(-.237,.91,1.303),(1.504,-1.426,.442),58,0)
    s.camera('Aft',(1.726,-3.828,2.423),(-3.818,.72,2.289),87,0)
    s.camera('Blue',(2.074,-.081,2.147),(45.,-2.13,1.177),99,-7.24)
    s.camera('Lift',(24.519,-16.332,-4.022),(-.112,.356,4.607),66,5.6)
    s.camera('Ascent',(18.324,7.348,12.221),(-1.527,.459,.72),71,-6.3)
    s.camera('Outside',(-32.61,22.14,10.418),(-1.448,.412,2.588),57,-6.517)
    s.camera('Wedge',(7.091,-9.613,4.213),(2.117,-6.962,2.115),61,3.871)
