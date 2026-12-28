"""Passenger version of B4. The first-person origin is the deformed seat's eye."""
from ue_levels import *
import ride_spec as ride

def cabin(s):
    for x in s.data['LFT-01']['instances']:
        key=x['key'];name=x['label']
        if key in ('Handrail','Washer'):continue
        if x.get('sample'):continue
        rider=x.get('zone')=='Rider'
        approach=x.get('zone')=='Jetway'
        parent=s.actors[x['parent']] if x['parent'] else s.actors['District'] if approach else None
        fld='45_Pier' if approach else '24_Seats/07A' if rider else '24_Seats' if x['movable'] and key!='Leaf' else '20_Environment/PressureHull'
        a=s.part('LFT-01',key,p=x['p'],q=x['q'],scale=x['s'],move=x['movable'],label=name,
                 folder=fld,parent=parent,shade=x.get('shade',True),collide=x.get('collide',True))
        if rider:a.set_actor_hidden_in_game(True)
    a=s.actors
    # The console is an instrument under the side window, on the sill.
    r=a['Repeater'].root_component
    r.set_relative_location(vec((2.217,-.365,.733)),False,True)
    r.set_relative_rotation(ROTS(pitch=27.),False,True)
    a['Repeater'].set_actor_scale3d(u.Vector(.638,.638,.638))
    for i,x in enumerate((-12.2,-9.44,-6.812)):
        s.lamp('Access_'+str(i),(x,0.,3.236),(.644,.793,1.),128.,4.83,(x+.369,0.,.243),57.,.478,False,parent=a['District'])
    s.lamp('BoardSign',(-6.46,-.741,2.719),(1.,.715,.494),66.,3.716,(-4.76,.173,2.1),61.,.31,False,parent=a['District'])
    s.lamp('SlipLight',(-8.531,3.263,2.71),(1.,.606,.311),514.,8.114,(-9.31,-1.04,.151),48.,.361,True,parent=a['District'])
    s.lamp('FloorLight',(-3.679,.163,2.799),(.56,.761,1.),62.,5.52,(-2.61,0,.041),57.,.252,False)
    for j,y in enumerate((-3.621,-1.698,.32,2.174)):
        s.lamp('Read_'+str(j),(.714,y-.423,2.591),(.77,.89,1.),12.3,3.26,(1.223,y,.723),42.,.127,j==2)
    s.lamp('BudRim',(.937,-.482,1.817),(1.,.529,.283),.763,1.342,ride.FLOWER,26.,.107,False)
    s.lamp('BudFill',(.25,-1.177,1.561),(.556,.771,1.),.317,1.067,ride.FLOWER,37.,.144,False)
    s.lamp('CuffLight',(1.552,.061,1.765),(1.,.653,.324),.69,2.217,(1.108,.028,.654),54.,.174,False)
    s.lamp('RimFront',(-.756,-.913,2.53),(.521,.717,1.),26.51,5.11,(1.316,.37,1.069),61.,.224,False)
    s.lamp('RimBack',(2.007,.892,2.474),(1.,.754,.451),47.3,4.86,(.816,.397,.982),49.,.131,True)
    s.start(ride.START,(0.,0.,ride.START[2]),ride.SEAT,ride.anchor(ride.RECLINE))
    # A map-local game mode only. Shared project input and all other maps are untouched.
    cls=E.load_blueprint_class('/Game/TWE/Gameplay/LFT/BP_LFT_Mode')
    if not cls:raise RuntimeError('Build the passenger blueprints before saving B4')
    s.world.get_world_settings().set_editor_property('default_game_mode',cls)
    for label,p,t,fov in (
        ('Pier',(-11.52,0.,1.812),(-5.121,0.,1.756),89.),
        ('Hatch',(-6.741,.231,1.851),(.813,.143,1.434),86.),
        ('Passenger',(-2.691,.092,1.541),(.761,-.159,1.233),91.),
        ('Chair',(-.522,.184,1.567),(1.129,.273,1.004),63.),
        ('SeatSide',(-.347,.021,1.256),(1.038,.318,1.27),64.),
        ('Gaze',ride.anchor(ride.RECLINE),(7.031,.149,1.543),90.),
        ('Bloom',(.957,-.357,1.467),(.633,-.827,1.272),38.),
        ('NextSeat',ride.anchor(ride.RECLINE),ride.FLOWER,83.),
        ('Knees',ride.anchor(),(1.117,-.153,.718),90.),
        ('Sitting',ride.anchor(),(1.122,-3.162,.973),90.),
        ('RearDoor',(-.827,-.618,1.52),(-6.749,.383,1.779),82.)):
        s.camera(label,p,t,fov)
