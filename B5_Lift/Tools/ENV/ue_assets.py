"""UE 5.9 editor-only import. Also used by ue_build. No runtime Python dependency."""
from pathlib import Path
import os, json, hashlib
import unreal as u
ENV=Path(__file__).resolve().parent
BASE=ENV.parents[1]
DATA=ENV/'Data'
CACHE=BASE/'Unreal'/'Saved'/'EnvImport'
CACHE.mkdir(exist_ok=True,parents=True)
ASSETS='/Game/TWE/Environment'
MAT=ASSETS+'/Materials'
TEX=MAT+'/Textures'
M=u.MaterialEditingLibrary
AT=u.AssetToolsHelpers.get_asset_tools()
E=u.EditorAssetLibrary
SM=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def load(path):
    r=E.load_asset(path) if E.does_asset_exist(path) else None
    return r
def save(obj):
    if not E.save_loaded_asset(obj,False): raise RuntimeError('Could not save '+str(obj))
    return obj
def make(name,dest,cls,factory):
    return load(dest+'/'+name) or AT.create_asset(name,dest,cls,factory())
def vec(p,scale=100.): return u.Vector(p[0]*scale,-p[1]*scale,p[2]*scale)
def orient(q):
    w,x,y,z=q
    return u.Quat(-x,y,-z,w).rotator()
def color(rgb):
    return u.LinearColor(*rgb,1)
def task(f,dest,opts=None):
    t=u.AssetImportTask()
    t.set_editor_properties(dict(filename=f.as_posix(),destination_path=dest,destination_name=f.stem,automated=True,replace_existing=True,save=False))
    if opts:
        t.set_editor_properties(dict(factory=u.FbxFactory(),options=opts))
    AT.import_asset_tasks([t])
    r=t.get_objects()
    if len(r)!=1: raise RuntimeError('Expected one asset for '+str(f)+' '+str(r))
    return r[0]
def dirty(file,target,detail='',force=False):
    h=hashlib.sha256(file.read_bytes() if file else b'twe-instance-v2')
    h.update(str(detail).encode('utf8'))
    marker=CACHE/(target.split('/')[-1]+'.hash')
    if not force and marker.exists() and marker.read_text()==h.hexdigest() and E.does_asset_exist(target):
        return None
    return lambda:marker.write_text(h.hexdigest())
def texture(name,force=False):
    f=BASE/'Resources/Textures/ENV'/name
    path=TEX+'/'+f.stem
    up=dirty(f,path,'tex3',force)
    if up is not None:
        tex=task(f,TEX)
        if f.stem=='T_LFT_Convection':
            tex.set_editor_properties(dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,
                never_stream=True,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS))
        elif f.stem in ('T_LFT_WeatherFront','T_LFT_WeatherCells','T_LFT_RegionalRock'):
            tex.set_editor_properties(dict(srgb=True,compression_settings=u.TextureCompressionSettings.TC_BC7,
                never_stream=True,max_texture_size=4096,mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE))
        elif f.stem=='T_ORB_Jupiter':
            tex.set_editor_properties(dict(srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,max_texture_size=8192))
        elif f.suffix=='.hdr':
            if not isinstance(tex,u.TextureCube):raise ValueError('Expected latlong cubemap '+str(tex))
        elif f.stem=='T_ORB_Altimetry_Mask':
            tex.set_editor_properties(dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_GRAYSCALE,never_stream=True))
        elif f.stem=='T_ORB_Lunar':
            tex.set_editor_properties(dict(srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,max_texture_size=8192))
        elif f.stem.endswith('_Grain'):
            tex.set_editor_properties(dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP))
        elif f.stem.endswith(('_Wear','_Mask','_Field')):
            tex.set_editor_properties(dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS))
        elif f.stem.endswith(('_Lamp','_Panel','_Stencil','_HUD')):
            tex.set_editor_properties(dict(srgb=True,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
        else:
            tex.set_editor_properties(dict(srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT))
        save(tex);up()
    tex=load(path)
    # A projected sky, a lookup table or a mapped instrument can be far more
    # detailed than the mesh texel density implies. Pin only the critical maps.
    critical=f.stem in {
        'T_LFT_Cellular_Mask','T_LFT_Catchment_Mask','T_LFT_Basalt_Mask','T_LFT_Roads_Mask','T_PH_Hide_Color','T_PH_Hide_Grain','T_PH_Twill_Color','T_PH_Twill_Grain','T_SH_Field','T_ICE_Field','T_ICE_Rime_Mask','T_ORB_Earth','T_ORB_Jupiter',
        'T_ORB_Cloud_Field','T_ORB_Clouds_Mask','T_ORB_Vortex','T_ORB_Perijove',
        'T_ORB_Starfield','T_ORB_Night','T_SH_Paint','T_LFT_Service','T_COR_Labels'
    } or f.stem.endswith(('_Lamp','_Panel','_Stencil','_HUD'))
    if critical and not tex.get_editor_property('never_stream'):
        tex.set_editor_property('never_stream',True)
        save(tex)
    return tex
class Shader:
    def __init__(self,name,mode='OPAQUE',unlit=False,two=False,sky=False):
        a=self.a=make('M_'+name,MAT,u.Material,u.MaterialFactoryNew)
        M.delete_all_material_expressions(a)
        a.set_editor_property('two_sided',two)
        a.set_editor_property('blend_mode',getattr(u.BlendMode,'BLEND_'+mode))
        a.set_editor_property('shading_model',getattr(u.MaterialShadingModel,'MSM_UNLIT' if unlit else 'MSM_DEFAULT_LIT'))
        if sky: a.set_editor_property('is_sky',True)
        self.n=0
    def node(self,kind,loc=None,**props):
        if loc is None: loc=(-1350,(self.n-3)*241); self.n+=1
        n=M.create_material_expression(self.a,getattr(u,'MaterialExpression'+kind),*loc)
        if props: n.set_editor_properties(props)
        return n
    def link(self,src,dst,name,out=''):
        if isinstance(src,tuple):src,out=src
        if not M.connect_material_expressions(src,out,dst,name):
            raise RuntimeError('Could not wire '+str((src,out,dst,name)))
    def output(self,src,name,out=''):
        if not M.connect_material_property(src,out,getattr(u.MaterialProperty,'MP_'+name)):
            raise RuntimeError('Bad material property '+name)
    def f(self,k,x=0):return self.node('ScalarParameter',parameter_name=k,default_value=x)
    def tint(self,key,default=(1,1,1)):return self.node('VectorParameter',parameter_name=key,default_value=color(default))
    def clock(self,loc=(-2019,773)):
        seconds=self.node('Time',loc)
        fixed=self.node('ScalarParameter',(loc[0],loc[1]+168),parameter_name='CaptureTime',default_value=-1.)
        return self.calc('return Manual < 0. ? Seconds : Manual;',dict(Seconds=seconds,Manual=fixed),1,(loc[0]+319,loc[1]),'Realtime or sampled time')
    def tex(self,tex,k=None,mode='COLOR'):
        if k: return self.node('TextureSampleParameter2D',texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode),parameter_name=k)
        return self.node('TextureSample',texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
    def calc(self,code,params,kind=3,xy=(-540,20),description='TWE'):
        inputs=[]
        for key in params:
            param=u.CustomInput()
            param.set_editor_property('input_name',key)
            inputs.append(param)
        n=self.node('Custom',xy,code=code,description=description,inputs=inputs,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(kind)))
        for key,src in params.items(): self.link(src,n,key)
        return n
    def mul(self,a,b,xy=(-438,-75)):
        n=self.node('Multiply',xy)
        self.link(a,n,'A');self.link(b,n,'B')
        return n
    def finish(self):
        if '-nullrhi' not in u.SystemLibrary.get_command_line().lower(): M.recompile_material(self.a)
        return save(self.a)
def standard(kind,tx):
    if kind=='Hull':
        sh=Shader(kind)
        from ue_fx import sample
        st=sh.node('TextureCoordinate',(-1910,-481))
        plate=sh.calc('return ST*.478;',dict(ST=st),2,(-1820,-340),'Plate grain / 2 m')
        blot=sh.calc('return ST.yx*float2(.300,.168);',dict(ST=st),2,(-1820,-160),'Wash streaks')
        wear=sample(sh,tx['T_SH_Wear.png'],st,'WearMap','MASKS',(-1390,-635))
        grain=sample(sh,tx['T_SH_Grain.png'],st,'GrainMap','NORMAL',(-1350,756))
        pbr=sample(sh,tx['T_PH_Patina_Color.jpg'],plate,'Surface','COLOR',(-1470,-109))
        history=sample(sh,tx['T_PH_Stain_Color.jpg'],blot,'Slurry','COLOR',(-1680,176))
        metal=sample(sh,tx['T_PH_Patina_Mask.jpg'],plate,'MetalResponse','MASKS',(-1030,619))
        surf=sample(sh,tx['T_PH_Patina_Grain.jpg'],plate,'PanelNormal','NORMAL',(-1040,950))
        pack=sample(sh,tx['T_PH_Powder_Color.jpg'],plate,'PackedSnow','COLOR',(-1340,120))
        mask=sample(sh,tx['T_PH_Powder_Mask.jpg'],plate,'IceResponse','MASKS',(-1410,434))
        sh.n=9
        base=sh.tint('Albedo')
        fade=sh.f('Wear',.64)
        frost=sh.f('Ice',0.)
        norm=sh.node('PixelNormalWS')
        cavity=sh.calc("""
float broken=saturate(.31*Weather.g+.48*Film.r+.49*Chips.r);
float top=smoothstep(.351,1.128,Up.z+broken*.73-.122);
float splash=smoothstep(.36,.67,Weather.b*.48+Chips.r*.72+Film.r*.34);
return saturate((top+.73*splash)*Ice);
""",dict(Weather=wear,Ice=frost,Up=norm,Chips=pbr,Film=history),1,(-835,-501),'Upward drift and chipped edges')
        cold=sh.calc("""
float patina=dot(Chips,float3(.35,.52,.13));
float wet=smoothstep(.023,.29,Film.r);
float3 paint=Albedo*lerp(1.,(.57+Weather.r*.31)*(.551+patina*3.86)*(.67+wet*.464),Wear);
float rough=saturate(Weather.b*1.9+patina*1.96-1.11)*Wear;
paint=lerp(paint,Chips*float3(.76,.92,1.088),rough*.66);
float3 powder=lerp(float3(.41,.51,.578),Powder*float3(.84,.942,1.059),Response.r);
return lerp(paint,powder,saturate(Snow*(.614+Weather.g*.526)));
""",dict(Albedo=base,Weather=wear,Wear=fade,Snow=cavity,Chips=pbr,Film=history,Powder=pack,Response=mask),3,(-431,-472),'Weathered steel and rime')
        sh.output(cold,'BASE_COLOR')
        sh.output(sh.calc('return clamp(Rough+((Weather.g-.532)*.34+(Response.g-.52)*.6)*Wear+Snow*.27,.164,.97);',dict(Rough=sh.f('Rough',.44),Weather=wear,Wear=fade,Response=metal,Snow=cavity),1,(-509,98),'Oiled and oxidised patches'),'ROUGHNESS')
        sh.output(sh.calc('return saturate((1.-Snow)*Metal*(.7+Response.b*.3));',dict(Metal=sh.f('Metal',.1),Snow=cavity,Response=metal),1,(-459,365)),'METALLIC')
        sh.output(sh.calc('return normalize(float3(G.xy*.63+N.xy*(.63+Wear*.31),1.));',dict(G=grain,N=surf,Wear=fade),3,(-481,792),'Pressing / shot blast'),'NORMAL')
        sh.output(metal,'AMBIENT_OCCLUSION','R')
    elif kind=='Lens':
        sh=Shader(kind,'TRANSLUCENT',True,True)
        tint=sh.tint('Albedo')
        fres=sh.node('Fresnel',exponent=3.5,base_reflect_fraction=.015)
        sh.output(sh.calc('return saturate(Tint*(.31+1.4*Fres));',{'Tint':tint,'Fres':fres}),'EMISSIVE_COLOR')
        sh.output(sh.calc('return min(.86,Glass+.62*Fres);',{'Glass':sh.f('Opacity',.19),'Fres':fres},1,(-480,320)),'OPACITY')
    elif kind=='Beacon':
        sh=Shader(kind,unlit=True,two=True)
        sh.output(sh.mul(sh.tint('Albedo'),sh.f('Glow',1.)),'EMISSIVE_COLOR')
    else:
        mask=kind in ('Mask','Glyph')
        glow=kind in ('Screen','Glyph')
        sh=Shader(kind,mode='MASKED' if mask else 'OPAQUE',two=True,unlit=glow)
        tex=sh.tex(tx['T_SH_Paint.png'],'Artwork')
        if glow:
            sh.output(sh.mul(tex,sh.f('Glow',1.)),'EMISSIVE_COLOR')
        else:
            sh.output(tex,'BASE_COLOR','RGB')
            sh.output(sh.f('Rough',.47),'ROUGHNESS')
            sh.output(sh.f('Metal',.14),'METALLIC')
        if mask: sh.output(tex,'OPACITY_MASK','A')
    return sh.finish()
def master_key(d):
    if d.get('shader'):return d['shader']
    if 'opacity' in d:return 'Lens'
    if d['tex']:
        if d.get('alpha'): return 'Glyph' if d['emit'] else 'Mask'
        return 'Screen' if d['emit'] else 'Print'
    return 'Beacon' if d['emit'] else 'Hull'
def materials(refresh=False):
    palette=json.loads((DATA/'materials.json').read_text(encoding='utf8'))
    from finishes import variants
    variants(palette)
    names={d['tex'] for d in palette.values() if d['tex']}|{'T_SH_Paint.png','T_SH_Wear.png','T_SH_Grain.png'}
    for d in palette.values(): names.update(d.get('maps',{}).values())
    names.update(p.name for p in (BASE/'Resources/Textures/ENV').glob('T_PH_*'))
    from ue_density import FIELDS,build_volume
    names.update(FIELDS)
    tx={f:texture(f) for f in sorted(names)}
    build_volume(tx)
    masters={}; result={}
    for k,d in palette.items():
        kind=master_key(d)
        if kind not in masters:
            a=load(MAT+'/M_'+kind)
            if not a or refresh or kind in os.getenv('TWE_SHADERS','').split(','):
                u.log('TWE_SHADER '+kind)
                if 'shader' in d:
                    from ue_fx import special
                    a=special(kind,tx)
                else: a=standard(kind,tx)
            masters[kind]=a
        name='MI_'+k
        path=MAT+'/'+name
        stamp=dirty(None,path,(kind,json.dumps(d,sort_keys=True)),refresh)
        if stamp:
            mi=make(name,MAT,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
            M.set_material_instance_parent(mi,masters[kind])
            M.clear_all_material_instance_parameters(mi)
            if kind in ('Hull','Lens','Beacon'):
                M.set_material_instance_vector_parameter_value(mi,'Albedo',color(d['color']))
            if kind in ('Hull','Print','Mask'):
                M.set_material_instance_scalar_parameter_value(mi,'Rough',d['rough'])
                M.set_material_instance_scalar_parameter_value(mi,'Metal',d['metal'])
            if kind=='Hull':
                snow={'IcePaint':.84,'White':.21,'Rescue':.32,'Orange':.27,'Cherry':.25,'Alloy':.25,'Lead':.22,'Rubber':.09,'Snow':1.,'Polar':.88}
                M.set_material_instance_scalar_parameter_value(mi,'Ice',d.get('ice',snow.get(k,0.)))
                M.set_material_instance_scalar_parameter_value(mi,'Wear',d.get('wear',.86 if k in snow else .46))
            if kind=='Lens': M.set_material_instance_scalar_parameter_value(mi,'Opacity',d['opacity'])
            if kind in ('Screen','Beacon','Glyph'): M.set_material_instance_scalar_parameter_value(mi,'Glow',d['emit'])
            if d.get('tex'): M.set_material_instance_texture_parameter_value(mi,'Artwork',tx[d['tex']])
            for key,t in d.get('maps',{}).items(): M.set_material_instance_texture_parameter_value(mi,key,tx[t])
            for key,v in d.get('scalar',{}).items(): M.set_material_instance_scalar_parameter_value(mi,key,v)
            for key,v in d.get('vector',{}).items(): M.set_material_instance_vector_parameter_value(mi,key,color(v))
            M.update_material_instance(mi)
            save(mi);stamp()
        result[k]=load(path)
    return result

def fbx_options():
    o=u.FbxImportUI()
    o.automated_import_should_detect_type=False
    o.import_mesh=True; o.import_as_skeletal=False
    o.set_editor_property('reset_to_fbx_on_material_conflict',True)
    o.import_materials=False; o.import_textures=False
    o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    a=o.static_mesh_import_data
    a.combine_meshes=True
    a.set_editor_property('reorder_material_to_fbx_order',True)
    a.generate_lightmap_u_vs=False
    a.auto_generate_collision=False
    a.convert_scene=False
    a.convert_scene_unit=True
    a.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS
    return o
def mesh_path(meta,d):return ASSETS+'/'+meta['code'].split('-')[0]+'/'+d['name']
def import_meshes(records,mats,force=False):
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
    n=0
    for meta in records.values():
        for key,d in meta['meshes'].items():
            path=mesh_path(meta,d);file=BASE/d['file']
            stamp=dirty(file,path,(d,'fbx7' if key=='N6' else 'fbx6'),force)
            if not stamp: continue
            u.log('TWE_FBX '+key)
            options=fbx_options()
            options.static_mesh_import_data.auto_generate_collision=d['collision']=='box'
            mesh=task(file,path.rsplit('/',1)[0],options)
            assert mesh.get_name()==d['name'],str(mesh)
            unseen=set(d['slots'])
            slots=list(mesh.static_materials)
            for index,slot in enumerate(slots):
                slot_name=str(slot.get_editor_property('imported_material_slot_name'))
                display=str(slot.material_slot_name)
                if not slot_name.startswith('MAT_'): slot_name=display
                if display!=slot_name: u.log('TWE_SLOT '+str((key,index,display,slot_name)))
                tag=slot_name.removeprefix('MAT_')
                if tag not in mats: raise ValueError((key,tag,d['slots']))
                slot.set_editor_property('material_interface',mats[tag]);unseen.discard(tag)
            mesh.set_editor_property('static_materials',slots)
            if unseen: raise ValueError(('Lost materials',key,unseen))
            for name,p in d['sockets'].items():
                s=mesh.find_socket(name)
                if not s:
                    s=u.StaticMeshSocket(outer=mesh)
                    s.set_editor_properties(dict(socket_name=name,relative_location=vec(p)))
                    mesh.add_socket(s)
                else: s.set_editor_property('relative_location',vec(p))
            collision=d['collision']
            if collision=='complex':
                mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            elif collision=='box':
                body=mesh.get_editor_property('body_setup')
                if hasattr(u,'KBoxElem'):
                    bb=mesh.get_bounds()
                    box=u.KBoxElem()
                    e=bb.box_extent
                    box.set_editor_properties(dict(center=bb.origin,x=e.x*2,y=e.y*2,z=e.z*2))
                    if key=='N6':
                        # The four 39 mm locating pins insert in the cradle. A box drawn to
                        # the pin tips would hit the raised socket lips before alignment.
                        box.set_editor_properties(dict(center=u.Vector(-5.5,0.,3.),x=109.,y=144.,z=66.))
                    agg=u.KAggregateGeom()
                    agg.set_editor_property('box_elems',[box])
                    body.set_editor_property('agg_geom',agg)
            if key in ('Scale100','Scale180','AxisX'):u.log('TWE_SCALE '+key+' '+str(mesh.get_bounds()))
            save(mesh);stamp();n+=1
    u.log('TWE_IMPORTED '+str(n))
def records():
    return {p.stem:json.loads(p.read_text(encoding='utf8')) for p in sorted(DATA.glob('*-??.json'))}
