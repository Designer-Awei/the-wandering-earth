"""The existing brake shaft with its walkways, a control booth and a real selectable finale."""
from ps_bore import *
from journeyset import pin
def polar(s):
    from summit import setfield
    return setfield(s)
def platform(s):
    # The reference tread has many recessed grilles. A single continuous, invisible foot plane
    # leaves the visible grooves intact and avoids ankle contacts with vertical faces.
    for a in s.actors:
        if a.get_actor_label().startswith(('Tread_','BridgeRail_')):nocollide(comp(a))
    block('Pavement',(-3134.,0.,329.4),(4000.,517.,24.))
    for h in [-1.,1.]:
        for x,w in [(-4136.,1794.),(-1978.,1690.)]:
            block('Banister', (x,h*259.,422.),(w,24.,181.))
        block('Pad',(-3038.,h*438.,331.3),(414.,429.,20.))
        block('Fascia',(-3038.,h*661.,432.),(474.,30.,208.))
        for x in (-3244.,-2834.):
            block('Keeper',(x,h*449.,437.),(21.,411.,207.))
    block('Glazing',(-1151.,0.,436.),(57.,725.,252.))
    block('Service',(-5086.,0.,427.),(75.,633.,267.))
    # The bay remains visibly open to the main shaft on the side opposite the chart.
    arm=s['Handle'];cc=comp(arm);cc.set_static_mesh(load(geo('ShiftLever')))
    props(cc,override_materials=[]);nocollide(cc)
    scene(arm,(-3097.4,-22.6,449.1),(0.,32.,0.))
    arm.set_actor_scale3d(V(.559,1.,.559))
    art('SteadyGrip',(-3102.,-68.5,441.85),0.,1.,'Brace')
    art('TransitDesk',(-3038.,564.,341.5),90.,1.,'Astrogation')
    block('Costep',(-3038.,564.,428.),(231.,86.,173.))
    block('Cradle',(-3094.,-8.,396.),(108.,195.,109.))
    art('PassLever',(-3116.,-134.,372.),0.,.264,'Pull')
    art('PassSky',(-3038.,589.,550.),90.,.739,'Chart')
    art('PassWatch',(-1287.,176.,426.),0.,.416,'Window')
    for h in [-1.,1.]:
        art('Conduit',(-3038.+h*89.,589.,499.),(0.,90.,0.),(.259,.229,.211),'Stand')
        pin('Index',(-1454.,h*211.,404.),(.217,.717,1.),4.78,242.,9.4)
    pin('ChartIdle',(-3038.,347.,548.),(.28,.687,1.),18.7,446.,27.)
    light('NorthRest',(-3042.,-366.,671.),(-3038.,-258.,438.),(.71,.786,1.),79.,116.,43.,587.,True)
def approach(s):
    art('Bulkhead',(-5014.,0.,340.2),180.,(.723,1.76,.816),'ServiceDoor')
    art('PassBaseExit',(-4976.,0.,621.),180.,.783,'ReturnLift')
    art('PassCore',(-4213.,0.,678.),0.,1.04,'Shaft')
    for h in (-1,1):
        y=235.*h
        tpl('LFT','TechBay',(-4688.,y,341.),h*90.,(.533,.791,.677))
        art('Conduit',(-4205.,y*.784,516.),(0.,90.,0.),(.841,.516,.462),'Upright')
        pin('TransferEdge',(-4412.,h*212.,461.),(1.,.37,.096),23.,351.)
    tpl('LFT','Headlining',(-4678.,0.,333.),0.,(1.,.409,.773))
    light('Return',(-4612.,-42.,656.),(-4851.,0.,416.),(.831,.897,1.),146.,128.,61.,621.,True)
def run():
    out=dict(source=fingerprint())
    s=Set('COR',7,(-4588.,-136.,441.,0.))
    refs=polar(s)
    platform(s);approach(s)
    for tag in PARTS:
        if tag not in refs:refs[tag]=s[tag]
    out['slots']={};out['links']={}
    for k,a in refs.items():
        assert isinstance(a,u.StaticMeshActor),k
        if k in ['Release','Handle'] or 'Ram' in k or 'Rotor' in k:
            assert get(comp(a),'mobility')==u.ComponentMobility.MOVABLE,k
        if k in ('ShiftLever','Handle','Plinth','Summit_Stream','COR_Jet','BaseFilament','Thermal_00'):
            out['slots'][k]=[t.get_name()if t else '-' for t in comp(a).get_materials()]
        if k in ('Base_03_Ram','UpperRotor','Handle'):
            out['links'][k]=[pose(a),xyz(get(comp(a),'relative_location'))]
    assert 'MI_Cherry' in out['slots']['Handle'],out['slots']
    unit0('Actuation',BORE,(0.,0.,0.),**{part(k):v for k,v in refs.items()})
    out['level']=s.save();out['intact']=fingerprint()
    o=next(a for a in ACTORS.get_all_level_actors()if a.get_class()==cl(BORE))
    for k in PARTS:assert get(o,part(k)),k
    out['references']=len(PARTS)
    return out

