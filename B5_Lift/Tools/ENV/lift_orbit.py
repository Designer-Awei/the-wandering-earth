"""Editable curved-Earth and high-cloud look for the assembly.
Only the remote datum uses a compressed scale (72 scene m per km).
All car, rail and port dimensions remain in real metres.
"""
from math import sin,cos,pi,tau,radians
import bpy
from mathutils import Vector, Euler
import lift_path
from kit import SOURCES
from lift_finish import _node, _range, _image, _mix

R=6371.
K=72.
N=240
def _body(name, shells):
    """Closed polar rings. Concentrate vertices inside the visible horizon.
    A cloud volume uses an outward outer boundary and a reversed inner one.
    """
    vertices=[];faces=[]
    phi=[(cos(j*tau/N),sin(j*tau/N)) for j in range(N)]
    lat=[j*.0034 for j in range(1,113)]
    last=lat[-1]
    lat.extend(last+(pi-last)*j/68 for j in range(1,68))
    for radius,inward in shells:
        pole=len(vertices)
        vertices.append((0.,0.,radius))
        offset=len(faces)
        for angle in lat:
            r,z=radius*sin(angle),radius*cos(angle)
            vertices.extend((r*x,r*y,z) for x,y in phi)
        end=len(vertices)
        vertices.append((0.,0.,-radius))
        for j in range(N):
            a=pole+1+j;b=pole+1+(j+1)%N
            faces.append((pole,a,b))
            for i in range(len(lat)-1):
                faces.append((a,a+N,b+N,b))
                a+=N;b+=N
            faces.append((a,end,b))
        if inward: faces[offset:]=[tuple(reversed(f)) for f in faces[offset:]]
    me=bpy.data.meshes.new(name)
    me.from_pydata(vertices,[],faces)
    me.polygons.foreach_set('use_smooth',[True]*len(faces))
    me.update()
    return me

def _object(name,mesh,parent,col,material,s=1.):
    o=bpy.data.objects.new(name,mesh)
    col.objects.link(o)
    o.parent=parent
    o.scale=(K*s,)*3
    # The surface and optical limb share topology with separate object slots.
    if not mesh.materials:mesh.materials.append(material)
    if material!=mesh.materials[0]:
        o.material_slots[0].link='OBJECT'
        o.material_slots[0].material=material
    o.display_type='BOUNDS'
    o.hide_select=True
    o.visible_shadow=False
    o.visible_diffuse=False
    o.visible_volume_scatter=False
    return o

def _mat(name):
    m=bpy.data.materials.new('LFT_'+name)
    m.use_nodes=True
    m.cycles.emission_sampling='NONE'
    tree=m.node_tree
    tree.nodes.clear()
    out=_node(tree,'ShaderNodeOutputMaterial','Cycles output',(1470,280))
    return m,tree,out

def _op(tree,operation,label,loc,*values):
    n=_node(tree,'ShaderNodeMath',label,loc,*values)
    n.operation=operation
    return n.outputs[0]

def _vec(tree,operation,label,loc,*values):
    n=_node(tree,'ShaderNodeVectorMath',label,loc,*values)
    n.operation=operation
    return n.outputs['Value'] if operation in ('DOT_PRODUCT','LENGTH') else n.outputs[0]

def _local(tree):
    return _node(tree,'ShaderNodeTexCoord','Globe space in km',(-2330,130)).outputs['Object']

def _incidence(tree):
    geo=_node(tree,'ShaderNodeNewGeometry','Near side',(-2170,980)).outputs
    return _vec(tree,'DOT_PRODUCT','Radial incidence',(-1950,960),geo['Incoming'],geo['Normal'])

def _set(tree,out,val,volume=False):
    tree.links.new(val,out.inputs['Volume' if volume else 'Surface'])

def _fade(tree,lo,hi,keys,span):
    n=_node(tree,'ShaderNodeValue','Approach',(-970,-880))
    keys(n.outputs[0],'default_value',span(lambda t:lift_path.segment(t,lo,hi),lo,hi,3))
    return n.outputs[0]

def _surface(keys,span):
    m,t,out=_mat('Earth_surface')
    p=_local(t)
    # The launch site faces the north pole of the local mesh. Rotate the
    # complete geographic basis to 77.7 E 35.8 N before reading the globe.
    axis=Euler((0.,radians(90.-35.8),radians(77.7))).to_matrix()
    g=[_vec(t,'DOT_PRODUCT','Geodetic '+name,(-2050,250-i*221),p,tuple(axis[i]))
       for i,name in enumerate('XYZ')]
    geo=_node(t,'ShaderNodeCombineXYZ','Planet normal',(-1830,130),*g).outputs[0]
    im=_node(t,'ShaderNodeTexEnvironment','Global reflectance',(-1580,178),geo)
    im.image=bpy.data.images.load(str(SOURCES/'T_ORB_Earth.jpg'),check_existing=True)
    a=_vec(t,'MULTIPLY','Catchment scale',(-2060,-481),p,(1./821.,-1./821.,0.))
    uv=_vec(t,'ADD','Departure region',(-1820,-486),a,(.296,.502,0.))
    rock=_image(t,(-1540,-342),uv,'T_LFT_RegionalRock.jpg',False)
    r2=_vec(t,'LENGTH','From launch',(-1830,-702),
             _vec(t,'SUBTRACT','Surface offset',(-2050,-726),p,(0.,0.,R)))
    fade=_range(t,'Break into continent',(-1560,-710),r2,95.,235.,0.,1.)
    ground=_mix(t,'MIX','Global terrain',(-1070,180),fade,rock,im.outputs[0])
    base=_mix(t,'MIX','Blue extinction',(-763,243),.29,ground,(.022,.086,.193,1.))
    mu=_incidence(t)
    rim=_range(t,'Long air column',(-1460,859),mu,.015,.64,.86,.108)
    tint=_mix(t,'MIX','Through the troposphere',(-417,342),rim,base,(.136,.299,.52,1.))
    albedo=_node(t,'ShaderNodeEmission','Earthshine',(11,304),tint,.81)
    tr=_node(t,'ShaderNodeBsdfTransparent','Separation',(26,-137))
    mix=_node(t,'ShaderNodeMixShader','Climb to survey altitude',(806,150),
              _fade(t,15.78,19.62,keys,span),tr.outputs[0],albedo.outputs[0])
    _set(t,out,mix.outputs[0])
    return m

def _limb(keys,span):
    # Chord through a 58 km atmospheric boundary. The green/amber lower
    # layers roll into a thin blue glow, then disappear above the limb.
    m,t,out=_mat('Airglow')
    mu=_incidence(t)
    column=_range(t,'Rayleigh column',(-1480,420),mu,.002,.135,0.,1.)
    column=_op(t,'POWER','Optical thickness',(-1200,421),column,3.8)
    top=_range(t,'Below the horizon',(-1510,118),mu,.135,.283,1.,.0)
    falloff=_op(t,'MULTIPLY','Falloff',(-929,368),column,top)
    rise=_fade(t,24.,31.,keys,span)
    strength=_op(t,'MULTIPLY','Twilight',(-693,208),falloff,rise)
    temp=_range(t,'Lower air colour',(-1210,850),mu,.119,.151,0.,1.)
    hue=_mix(t,'MIX','Ozone and dust',(-688,870),temp,(.098,.402,1.31,1.),(.912,.617,.46,1.))
    sky=_node(t,'ShaderNodeEmission','Limb light',(-44,475),hue,strength)
    tr=_node(t,'ShaderNodeBsdfTransparent','Clear sky',(-31,70))
    total=_node(t,'ShaderNodeAddShader','Slant column',(480,176),tr.outputs[0],sky.outputs[0])
    _set(t,out,total.outputs[0])
    return m

def _weather(keys,span):
    # This mesh encloses space between two concentric surfaces. Only the
    # regional moisture distribution comes from an image. Cloud extinction
    # and light vary with all three coordinates, including altitude.
    m,t,out=_mat('High_weather')
    m.cycles.volume_sampling='DISTANCE'
    m.cycles.volume_step_rate=1.32
    p=_local(t)
    r=_vec(t,'LENGTH','Radius',(-2080,802),p)
    h=_op(t,'SUBTRACT','Elevation in km',(-1840,794),r,R)
    uv=_vec(t,'MULTIPLY','Weather station scale',(-2050,266),p,(1/3193.,-1/3193.,0.))
    uv=_vec(t,'ADD','Weather station origin',(-1820,214),uv,(.515,.374,0.))
    front=_image(t,(-1560,247),uv,'T_LFT_WeatherFront.jpg',True)
    cells=_vec(t,'MULTIPLY','Storm cells',(-2010,-191),p,(.041,.056,.224))
    noise=_node(t,'ShaderNodeTexNoise','Three dimensional cell walls',(-1750,-226),cells)
    for name,value in [('Scale',1.),('Detail',2.65),('Roughness',.54),('Distortion',.18)]:
        noise.inputs[name].default_value=value
    swell=_op(t,'MULTIPLY_ADD','Vertical mixing',(-1350,-124),noise.outputs['Fac'],1.26,-.545)
    moisture=_op(t,'ADD','Moisture',(-1020,101),front,swell)
    base=_range(t,'Condensation level',(-1420,931),h,.43,1.8,0.,1.)
    rise=_range(t,'Cloud top',(-1120,556),moisture,.12,.98,1.35,7.4)
    fall=_op(t,'SUBTRACT','Tower profile',(-817,518),rise,h)
    lid=_range(t,'Inversion',(-552,524),fall,-.71,.94,0.,1.)
    wet=_range(t,'Saturation',(-724,33),moisture,.173,.605,.0,.0133)
    d=_op(t,'MULTIPLY','Lower vapour',(-401,46),base,wet)
    d=_op(t,'MULTIPLY','Upper vapour',(-185,58),d,lid)
    sigma=_op(t,'MULTIPLY','Extinction',(34,37),d,_fade(t,16.9,20.35,keys,span))
    light=_range(t,'Illuminated tops',(-104,680),h,1.,6.3,.05,1.)
    hue=_mix(t,'MIX','Earth bounce and sunlight',(131,703),light,
             (.245,.33,.492,1.),(1.21,1.109,.987,1.))
    gas=_node(t,'ShaderNodeVolumePrincipled','Optical depth',(828,471))
    gas.inputs['Color'].default_value=(.0,.0,.0,1.)
    gas.inputs['Absorption Color'].default_value=(.0,.0,.0,1.)
    for slot,signal in [('Density',sigma),('Emission Color',hue),('Emission Strength',sigma)]:
        t.links.new(signal,gas.inputs[slot])
    _set(t,out,gas.outputs[0],True)
    return m

def _sky(scene,keys,span):
    t=scene.world.node_tree
    sky=t.nodes['Background']
    existing=sky.inputs['Color'].links[0].from_socket
    direction=_node(t,'ShaderNodeTexCoord','Sky vectors',(-1543,-719)).outputs['Generated']
    facing=_vec(t,'DOT_PRODUCT','Sunward',(-1320,-821),direction,tuple(Vector((1.,.06,.117)).normalized()))
    height=_node(t,'ShaderNodeSeparateXYZ','View elevation',(-1310,-1190),direction).outputs['Z']
    elevation=_range(t,'Horizon haze',(-994,-1086),height,-.072,.72,1.,0.)
    veil=_mix(t,'MIX','Dusk canopy',(-728,-1076),elevation,(.094,.205,.379,1.),(.678,.492,.362,1.))
    halo=_range(t,'Solar halo',(-1040,-734),facing,.671,1.,0.,1.)
    solar=_op(t,'POWER','Forward lobe',(-778,-692),halo,4.)
    disk=_range(t,'Sun',(-766,-438),facing,.99993,.999988,0.,1.)
    air=_mix(t,'ADD','Glowing sky',(-498,-811),solar,veil,(1.904,1.004,.312,1.))
    glow=_mix(t,'ADD','Sun disk',(-239,-729),disk,air,(31.,13.,5.12,1.))
    atmospheric=_mix(t,'ADD','Warm ascent',(4,-303),.939,existing,glow)
    stars=_node(t,'ShaderNodeTexEnvironment','Distant stars',(-486,-1548),direction)
    stars.image=bpy.data.images.load(str(SOURCES/'T_ORB_Starfield.png'),check_existing=True)
    space=_mix(t,'ADD','Deep sky',(-74,-1351),.88,(.00081,.00124,.0039,1.),stars.outputs[0])
    ramp=_node(t,'ShaderNodeValue','Beyond the air',(63,-819)).outputs[0]
    keys(ramp,'default_value',span(lambda t:lift_path.segment(t,12.,28.84),11.8,29.,6))
    mix=_mix(t,'MIX','Upper sky',(313,-405),ramp,atmospheric,space)
    sky.location=(635,-307)
    t.links.new(mix,sky.inputs['Color'])
    for n in t.nodes:
        if n.type=='OUTPUT_WORLD':n.location=(953,-224)

def build(scene,collection,keys,span,moment):
    _sky(scene,keys,span)
    pivot=bpy.data.objects.new('Orbit_Reference',None)
    collection.objects.link(pivot)
    pivot.empty_display_size=2.
    pivot.rotation_mode='QUATERNION'
    pivot['metres_per_remote_km']=K
    def axis(t):
        a=lift_path.segment(lift_path.height(t),.32,1.)
        return Vector((-.137*a,-.028*a,1.)).normalized()
    def position(t):
        a=lift_path.segment(lift_path.height(t),.426,1.)
        survey=.074+.001*lift_path.ascent(t)+185.*a**1.61
        # Keep the entire lower ground district above the remote proxy
        # until aerial perspective blends it into the regional survey.
        height=17.7+(max(.0,survey-17.7)**2+.72)**.5
        return tuple(-axis(t)*K*(R+height))
    keys(pivot,'location',span(position,15.,42.,3))
    keys(pivot,'rotation_quaternion',span(lambda t:Vector((0,0,1)).rotation_difference(axis(t)),15.,42.,3))
    unit=_body('Geodetic_grid',[(R,False)])
    ground=_object('Earth',unit,pivot,collection,_surface(keys,span))
    limb=_object('Earth_atmosphere',unit,pivot,collection,_limb(keys,span),(R+58.)/R)
    cloud_grid=_body('Concentric_weather',[(R+8.3,False),(R+.41,True)])
    cloud=_object('Regional_weather',cloud_grid,pivot,collection,_weather(keys,span))
    for o,first in [(ground,15.66),(cloud,16.78),(limb,23.83)]:
        keys(o,'hide_render',[(1,True),(moment(first),False)],step=True)
    return ground,cloud,limb
