"""Preserve the source suit's normals and material breakup on a new, opaque mission visor and dark alternative finishes."""
from ps_models import *
import math
C=u.LinearColor
def shader(code,tint,gray,newname):
    source=CH+'/Materials/M_SH_01_Cabin_'+code
    dest=MAT+'/M_PS_'+newname
    src=load(source)
    if AS.does_asset_exist(dest)and ARG!='renew':return load(dest)
    if AS.does_asset_exist(dest):
        dst=load(dest)
        return dst
    dst=AS.duplicate_asset(source,dest);assert dst
    props(dst,blend_mode=u.BlendMode.BLEND_OPAQUE,used_with_skeletal_mesh=True)
    ed=Shader.__new__(Shader);ed.obj=dst;ed.n=newname
    col=TES.get_material_property_input_node(dst,MP.MP_BASE_COLOR)
    pin=TES.get_material_property_input_node_output_name(dst,MP.MP_BASE_COLOR)
    assert col
    if gray:
        grey=ed.node('Desaturation',188,-535);ed.input(col,grey,'',str(pin))
        ed.input(ed.node('Constant',91,-278,r=gray),grey,'Fraction')
        col=grey;pin=''
    tint0=ed.node('VectorParameter',388,-227,parameter_name='FaceTint'if code=='Glass'else 'Cloth',default_value=C(*tint,1.))
    mix=ed.mul(col,tint0,645,-532,str(pin))
    ed.use(mix,'BASE_COLOR')
    if code=='Glass':
        # Preserve the source micro-normal and use a dark front with a cool, grazing-angle reflection.
        ed.use(ed.node('Constant',768,292,r=.73),'METALLIC')
        ed.use(ed.node('Constant',768,411,r=.257),'ROUGHNESS')
        fr=ed.node('Fresnel',178,800,exponent=3.5,base_reflect_fraction=.033)
        rim=ed.node('Constant3Vector',456,1010,constant=C(.069,.154,.183,1.))
        ed.use(ed.mul(fr,rim,722,897),'EMISSIVE_COLOR')
    return ed.done()
def mount():
    pose=read(B/'Data/Spine.json')['Ready'];out={}
    for k,bone in [('Jet','spine_03'),('Crown','head'),('Yoke','spine_03')]:
        xyz0,angles=pose[bone]
        r=R(roll=angles[0],pitch=angles[1],yaw=angles[2])
        target=R()
        local=u.MathLibrary.normalized_delta_rotator(target,target)
        tr=u.Transform(location=V(*xyz0),rotation=r)
        base=u.Transform(location=V(*xyz0),rotation=target)
        loc=u.MathLibrary.make_relative_transform(base,tr)
        turn=loc.rotation.rotator()
        out[k]=dict(socket=bone,at=xyz(loc.translation),rot=[turn.pitch,turn.yaw,turn.roll],world=xyz0)
    dump(B/'Data/FlightSockets.json',out)
    return out
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    a=mount()
    mat=tex('T_PS_Marks',F,'color',MAT,True)
    save(props(mat,never_stream=True))
    mats=[]
    for k,c,s,n in [('Glass',(.355,.547,.644),.0,'Shield'),('Spacesuit',(.09,.125,.16),.68,'Rival'),('Helmet',(.092,.124,.158),.76,'RivalHead')]:
        q=shader(k,c,s,n)
        mats.append((q.get_path_name(),str(get(q,'blend_mode')),str(get(q,'used_with_skeletal_mesh'))))
    data=read(B/'Data/Geo/Models.json')
    for name in ['SM_PS_Jet','SM_PS_Crown','SM_PS_Yoke']:
        if not AS.does_asset_exist(MODELS+'/'+name) or ARG=='kit':static(name,data[name],True)
    return dict(materials=mats,kit=a)

