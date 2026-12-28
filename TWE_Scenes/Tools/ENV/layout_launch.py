"""Inertial frames attached to the launch port and to the moving elevator."""
from ue_levels import *
from layout_wheel import light_group,area
def layout_launch(s):
    dock=s.actors['District']
    for x in s.data['LFT-02']['instances']:
        if x.get('zone')!='Launch':continue
        parent=s.actors[x['parent']] if x['parent'] else dock
        a=s.part('LFT-02',x['key'],p=x['p'],q=x['q'],scale=x['s'],move=True,label=x['label'],
                 folder='54_Coast/Boarding',parent=parent,shade=x.get('shade',True),collide=False)
        c=a.static_mesh_component
        c.set_cull_distance(97900.)
    # The heads carry the warm spill with them as they withdraw.
    for sign,side in ((1,'L'),(-1,'R')):
        a=s.actors['FeedHead_'+side]
        s.lamp('Watch_'+side,(-1.27,.58*sign,.521),(1.,.211,.057),76.,3.81,soft=.31,parent=a)
        s.lamp('Clutch_'+side,(5.674,3.731*sign,3.751),(.72,.849,1.),822.,8.374,
               (7.926,3.549*sign,.916),47.,.401,False,parent=dock)
    s.lamp('QuayFill',(7.871,-1.173,3.233),(1.,.626,.363),1329.,14.23,(11.74,-.43,.58),
           57.,.617,False,parent=dock)
    s.camera('Board',(4.141,.741,1.811),(11.946,.481,1.136),86.)
    s.camera('ReleaseL',(5.217,1.892,1.622),(7.649,2.54,1.351),67.)
    s.camera('Yard',(-18.253,-28.31,11.601),(5.341,1.076,6.83),62.)

def band(s):
    for j in (-5,0,5):
        leader=s.actors[f'Mag_1_{j}']
        for sign in (-1,1):
            for k in range(j-2,j+3):
                actor=s.actors[f'Mag_{sign}_{k}']
                if actor!=leader:set_parent(actor,leader,False)

def upper(s):
    for x in s.data['LFT-02']['instances']:
        zone=x.get('zone')
        if zone not in ('Track','Transit','Strand','Vehicle'):continue
        parent=s.actors[x['parent']] if x['parent'] else None
        a=s.part('LFT-02',x['key'],p=x['p'],q=x['q'],scale=x['s'],move=zone!='Strand',label=x['label'],
                 folder='55_Transfer/'+zone,parent=parent,shade=x.get('shade',True),collide=False)
        c=a.static_mesh_component
        c.set_editor_property('lighting_channels',light_group(1))
        if zone in ('Transit','Vehicle'):c.set_cull_distance(351400.)
    area('PlanetFill',ZERO,(-.317,.438,-.459),.184,(.31,.623,1.),1,False)
    s.camera('Fleet',(4.17,.261,2.313),(427.,69.,19.36),73.)
    s.camera('Shuttle',(31.71,-21.7,-12.417),(86.,-19.02,1.13),39.)
    s.camera('Hoist',(1.741,-3.941,2.339),(86.,-19.02,1.873),87.)

def distant(s):
    # Geometric match to the ORB wheel with its actual two bearings. Compress
    # the orbital distance for a legible silhouette from the inside of B4.
    from lift_path import crossing
    for x in s.data['ORB-02']['instances']:
        if x.get('zone')!='Wheel':continue
        if x['key'] in ('Rigging','Peripheral','LongCell','RadialDock'):continue
        root=x['parent'] is None
        parent=s.actors['HighClamps'] if root else s.actors['Link_'+x['parent']]
        p=crossing(0.) if root else x['p']
        size=(6.423,)*3 if root else x['s']
        q=IDENT if root else x['q']
        a=s.part('ORB-02',x['key'],p=p,q=q,scale=size,move=True,label='Link_'+x['label'],
                 folder='55_Transfer/Station',parent=parent,shade=True,collide=False)
        if root:a.root_component.set_relative_rotation(ROTS(pitch=-50.,yaw=37.6,roll=-8.),False,True)
        c=a.static_mesh_component
        c.set_editor_property('lighting_channels',light_group(2))
    area('HighSun',ZERO,(.813,-.426,.331),10.43,(1.,.812,.484),2,True,.674)
    area('HighBounce',ZERO,(-.652,-.613,-.486),.756,(.443,.691,1.),2,False)
    area('NorthEdge',ZERO,(-.374,.894,.396),1.361,(.667,.874,1.),2,False)
    s.camera('Sightline',(3.916,.214,1.916),(3914.,125.,52.),48.)
