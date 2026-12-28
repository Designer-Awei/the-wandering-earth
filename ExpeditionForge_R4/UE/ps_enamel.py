"""Physically separate oxide, ceramic coating, satin and worn edges on the custom field kit."""
from ps_thread import *
def enamel(transit=False):
    ref=transit=='ref'
    sh=Shader('PS_Enamel_Ref' if ref else 'PS_Enamel_Transit' if transit else 'PS_Enamel');node=sh.node
    uv=node('TextureCoordinate',-3152,-854,coordinate_index=1)
    wear=node('TextureCoordinate',-2939,763,coordinate_index=2)
    def atlas(s,y):
        n=node('TextureSample',-2753,y,texture=load(MAT+'/T_PS_Alloy_'+s),sampler_type=S.SAMPLERTYPE_MASKS if s=='ORM'else S.SAMPLERTYPE_COLOR)
        sh.input(uv,n,'UVs')
        return n
    def add(a,b,x,y,sa='',sb=''):
        out=node('Add',x,y)
        if type(a)in (int,float):out.set_editor_property('const_a',a)
        else:sh.input(a,out,'A',sa)
        if type(b)in (int,float):out.set_editor_property('const_b',b)
        else:sh.input(b,out,'B',sb)
        return out
    def maxnode(a,b,x,y,sa='',sb=''):
        out=node('Max',x,y);sh.input(a,out,'A',sa);sh.input(b,out,'B',sb);return out
    def blend(a,b,t,x,y,sa='',sb=''):
        o=node('LinearInterpolate',x,y)
        for v,pin,out in [(a,'A',sa),(b,'B',sb),(t,'Alpha','')]:
            if type(v)in (int,float):o.set_editor_property('const_'+pin.lower(),v)
            else:sh.input(v,o,pin,out)
        return o
    paint=atlas('BC',-1634);orm=atlas('ORM',-1160);emit=atlas('E',-684)
    sheet=node('TextureSample',-2739,-185,texture=surface('Transit_BC'if transit else 'Film_BC'),sampler_type=S.SAMPLERTYPE_COLOR)
    micro=node('TextureSample',-2726,266,texture=surface('Transit_ORM'if transit else 'Film_ORM'),sampler_type=S.SAMPLERTYPE_MASKS)
    grain=node('TextureSample',-1710,1126,texture=surface('Transit_N')if transit else load(METAL+'N'),sampler_type=S.SAMPLERTYPE_NORMAL)
    light=node('ComponentMask',-2466,871,r=True,g=False,b=False,a=False);sh.input(wear,light,'')
    floor=add(sh.mul(light,.571 if ref else .666 if transit else .67,-2141,808),micro,-1834,674,'','B')
    line=add(floor,-1.032 if ref else -.848 if transit else -.823,-1551,602)
    scuff=node('Saturate',-998,699);sh.input(sh.mul(line,1.21 if ref else 1.318 if transit else 1.722,-1273,686),scuff,'')
    grain0=sh.mul(paint,blend(1.,sheet,.241 if ref else .917,-2145,-188,'','RGB'),-1765,-1419,'RGB')
    shade=sh.mul(grain0,blend(1.,orm,.676 if ref else .584 if transit else .337,-2025,-946,'','R'),-1437,-1294)
    zinc=node('Constant3Vector',-1242,-1559,constant=u.LinearColor(.208,.211,.21,1.) if transit else u.LinearColor(.298,.303,.301,1.))
    sh.use(blend(shade,zinc,scuff,-675,-1471),'BASE_COLOR')
    sh.use(maxnode(orm,scuff,-532,-847,'B'),'METALLIC')
    sh.use(sh.mul(orm,micro,-727,-633,'R','R'),'AMBIENT_OCCLUSION')
    mid=add(.081 if ref else .103 if transit else .045,sh.mul(orm,.786,-2001,-654,'G'),-1384,-601)
    variation=sh.mul(add(micro,-.47,-2011,79,'G'),.379 if ref else .64,-1519,92)
    sh.use(add(mid,variation,-812,56),'ROUGHNESS')
    flat=node('Constant3Vector',-1354,1432,constant=u.LinearColor(0.,0.,1.,1.))
    n=blend(flat,grain,.32 if ref else .65,-1108,1217,'','RGB')
    norm=node('Normalize',-705,1221);sh.input(n,norm,'');sh.use(norm,'NORMAL')
    sh.use(sh.mul(emit,5.6,-613,416,'RGB'),'EMISSIVE_COLOR')
    return sh.done()
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    report={}
    if ARG in ('','material','all'):
        report['material']=enamel().get_path_name()
    fallback=['Crown','Yoke','Jet','Lux','Ion','Cell']
    names=fallback if ARG in ('all','model') else fallback[:3] if ARG=='flight'else fallback[3:]if ARG=='grip'else [] if ARG in ('','material')else[ARG]
    data=read(B/'Data/Geo/Models.json')
    for k in names:
        assert k in fallback
        name='SM_PS_'+k
        meta=data[name]
        report[k]=static(name,meta,True)
        log('Shell '+k+' '+str(meta['triangles'])+' '+str(meta['slots']))
    return report
