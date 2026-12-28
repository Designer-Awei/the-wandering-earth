"""Single-cook pressure suit materials and independently importable full/POV meshes."""
from ps_models import *
ROOT=BASE+'/Character'
KIT=ROOT+'/Surfaces'
BODY=ROOT+'/SK_PS_Arctic'
Q=B/'Art/Outfit'
sys.path.insert(0,str(B/'Art'))
from panels import TILES
SLOT='PS_Under'
V4=u.LinearColor
SOURCES={}
def surface(n):
    if n in SOURCES:return SOURCES[n]
    name='T_PS_'+n
    if n.startswith('Under')and n!='Under_BC':
        obj=load(CH+'/Materials/Textures/T_SH_01_Cabin_Spacesuit_'+n[6:])
    else:
        role='normal'if n.endswith('_N')else'mask'if n.endswith('_ORM')else 'color'
        renew=ARG in ('renew',n)or(ARG=='cloth' and n.startswith(('Twill','Warp')))
        obj=tex(name,Q,role,KIT,renew)
        if role=='mask'and get(obj,'mip_gen_settings')==u.TextureMipGenSettings.TMGS_NO_MIPMAPS:
            props(obj,mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP);save(obj)
    SOURCES[n]=obj
    return obj
def create(k,variant=''):
    sh=Shader(k+variant);node=sh.node
    props(sh.obj,used_with_skeletal_mesh=True)
    def t(n,x,y,c=None):
        h=S.SAMPLERTYPE_NORMAL if n.endswith('_N')else S.SAMPLERTYPE_MASKS if n.endswith('_ORM')else S.SAMPLERTYPE_COLOR
        z=node('TextureSample',x,y,texture=surface(n),sampler_type=h)
        if c is not None:sh.input(c,z,'UVs')
        return z
    def col(a,x,y):
        return node('VectorParameter',x,y,parameter_name='Shade',default_value=V4(*a,1.))
    def scalar(a,x,y):return node('Constant',x,y,r=a)
    def add(a,b,x,y,sa='',sb=''):
        n=node('Add',x,y)
        if type(a)in (int,float):n.set_editor_property('const_a',a)
        else:sh.input(a,n,'A',sa)
        if type(b)in (int,float):n.set_editor_property('const_b',b)
        else:sh.input(b,n,'B',sb)
        return n
    def mask(src,k,x,y):
        z=node('ComponentMask',x,y,r=k==0,g=k==1,b=k==2,a=False);sh.input(src,z,'');return z
    def detail(n,amt,x,y):
        co=node('Constant3Vector',x-370,y+202,constant=V4(0.,0.,1.,1.))
        m=node('LinearInterpolate',x,y,const_alpha=amt)
        sh.input(co,m,'A');sh.input(n,m,'B','RGB')
        out=node('Normalize',x+235,y);sh.input(m,out,'');sh.use(out,'NORMAL')
    if k=='PS_Under':
        bc=t('Under_BC',-1447,-818)
        orm=t('Under_ORM',-1425,-305)
        n=t('Under_N',-1424,202)
        shade=sh.mul(bc,col([1.,1.,1.]if not variant else [.143,.174,.189]if variant=='_D17' else [.18,.21,.23],-1275,-1044),-955,-681,'RGB','RGB')
        sh.use(sh.mul(shade,add(.63,sh.mul(orm,.37,-945,-92,'R'),-655,-72),-343,-637),'BASE_COLOR')
        sh.use(orm,'AMBIENT_OCCLUSION','R');sh.use(orm,'METALLIC','B')
        sh.use(add(.128,sh.mul(orm,.8,-946,163,'G'),-487,184),'ROUGHNESS')
        sh.use(n,'NORMAL','RGB')
    elif k=='PS_Patch':
        props(sh.obj,two_sided=True)
        sh.use(t('Reference'if variant=='_Ref'else'Shift'if variant=='_D17'else'Crew' if variant=='_Transit'else'Patch',-1444,-871),'BASE_COLOR','RGB')
        sh.use(scalar(.568,-556,-349),'ROUGHNESS')
        sh.use(scalar(.042,-569,-169),'METALLIC')
        detail(t('Twill_N',-1446,51),.29,-780,122)
    else:
        tint,r,metal,pattern,strength=TILES[k]
        cloth=pattern!='Film'
        if variant=='_Red':
            tint=[v*(.16 if k=='PS_Canvas'else .4)for v in tint]
            if k=='PS_Tape':tint=[.342,.073,.031]
        # Several small sewn components are open strips.
        if cloth:props(sh.obj,two_sided=True)
        layer='Twill'if cloth else'Film'
        albedo=t(layer+'_BC',-2163,-1001)
        grain=t(layer+'_ORM',-2135,-411)
        n=t(pattern+'_N',-2173,314)
        uv=node('TextureCoordinate',-2205,-1482,coordinate_index=1)
        close=mask(uv,0,-1900,-1531);flip=mask(uv,1,-1900,-1364)
        broad=node('OneMinus',-1704,-1338);sh.input(flip,broad,'')
        ao=sh.mul(close,broad,-1528,-1463)
        shadow=add(.33,sh.mul(ao,.67,-1206,-1374),-942,-1350)
        colr=sh.mul(albedo,col(tint,-1937,-1159),-1472,-894,'RGB','RGB')
        if k=='PS_Gold':
            # The shield is opaque, with soft highlights at the front and harder grazing reflections.
            sh.use(colr,'BASE_COLOR')
            spec=node('Fresnel',-790,864,exponent=4.75,base_reflect_fraction=.038)
            environment=sh.mul(spec,node('Constant3Vector',-759,1216,constant=V4(.038,.025,.016,1.)),-483,1062)
            sh.use(environment,'EMISSIVE_COLOR')
        else:sh.use(sh.mul(colr,shadow,-620,-990),'BASE_COLOR')
        sh.use(sh.mul(broad,grain,-774,-737,'','R'),'AMBIENT_OCCLUSION')
        g=add(grain,-.698 if cloth else -.47,-1365,-518,'G')
        rough=add(r,sh.mul(g,.62 if cloth else .56 if k!='PS_Gold'else .137,-990,-424),-619,-357)
        sh.use(rough,'ROUGHNESS')
        sh.use(node('ScalarParameter',-555,-74,parameter_name='Metal',default_value=metal),'METALLIC')
        sh.use(scalar(.298 if cloth else .5,-526,90),'SPECULAR')
        detail(n,strength,-1145,323)
    return sh.done()
def import_body(fp=False,replace=False,cut=False):
    p='SK_PS_Interdictor'if cut else'SK_PS_Arctic'+('_FP'if fp else'')
    path=ROOT+'/'+p
    sk=load(SKEL)
    if replace or not AS.does_asset_exist(path):
        tk=u.FBXImportType.FBXIT_SKELETAL_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=tk,mesh_type_to_import=tk,
            import_as_skeletal=True,import_mesh=True,import_materials=False,import_textures=False,import_animations=False,create_physics_asset=False,skeleton=sk)
        props(get(opt,'skeletal_mesh_import_data'),convert_scene=True,convert_scene_unit=True,import_uniform_scale=1.0,update_skeleton_reference_pose=False,
            normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        a=task(Q/(p+'.fbx'),ROOT,u.SkeletalMesh,opt,replace)
    else:a=load(path)
    assert get(a,'skeleton')==sk
    mats=list(get(a,'materials'));ids=[]
    for mat in mats:
        name=str(get(mat,'material_slot_name'));ids.append(name)
        assert name in [*TILES,'PS_Patch','PS_Under'],(name,ids)
        if cut: name+='_D17';ids[-1]=name
        props(mat,material_interface=load(MAT+'/M_'+name))
    props(a,materials=mats)
    assert all(get(x,'material_interface')==load(MAT+'/M_'+k) for x,k in zip(get(a,'materials'),ids))
    save(a)
    info=dict(asset=path,slots=ids,skeleton=sk.get_path_name(),sha256=hashlib.sha256((Q/(p+'.fbx')).read_bytes()).hexdigest())
    log('Suit mesh: '+p+' '+','.join(ids))
    assert cut or 'PS_Under'in ids and 'PS_Canvas'in ids and 'PS_Patch'in ids
    return info
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    report={}
    if ARG not in ('asset','hands','body','geo'):
        for k in [*TILES,'PS_Under','PS_Patch']:
            m=create(k)
            log('Woven '+m.get_name())
            if k in ['PS_Under','PS_Canvas','PS_Tape','PS_Dark']:create(k,'_Red')
        report=dict(tiles=list(SOURCES),surfaces=list(TILES))
    if ARG in ('all','geo','asset','hands','body'):
        for fp in (False,True):
            if (ARG=='hands'and not fp)or(ARG=='body'and fp):continue
            report['fp'if fp else'body']=import_body(fp,ARG!='asset')
    return report
