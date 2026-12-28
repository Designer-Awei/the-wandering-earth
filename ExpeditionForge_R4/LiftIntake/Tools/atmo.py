from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

import hashlib
M=u.MaterialEditingLibrary
def expr(m):
    nodes=[]
    for prop in (u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_OPACITY):
        x=M.get_material_property_input_node(m,prop)
        if x:nodes.append(x)
    seen=set()
    while nodes:
        a=nodes.pop(0)
        if path(a)in seen:continue
        seen.add(path(a))
        if isinstance(a,u.MaterialExpressionCustom):return a
        nodes.extend([b for b in M.get_inputs_for_material_expression(m,a) if b])
    for sub in [':MaterialExpressionCustom_0',':'+m.get_name()+'EditorOnlyData.MaterialExpressionCustom_0']:
        n=u.find_object(None,path(m)+sub)
        if n and isinstance(n,u.MaterialExpressionCustom):return n
    raise ValueError('No shader '+path(m)+' '+str(seen))
def fp(x):return hashlib.sha256(x.encode('utf8')).hexdigest()
def analyze(d):
    assert SITE=='simulation' and ROOT==(H/'Build/Sim').resolve()
    d['materials']={}
    for name in ('Stratum','BoilerPlume'):
        mat=asset(LOC+'/Environment/Materials/M_'+name)
        n=expr(mat)
        f=L/(NAME+'_'+name+'.hlsl')
        code=get(n,'code')
        f.write_bytes(code.encode('utf8'))
        rec=d['materials'][name]=dict(mat=path(mat),shader=path(n),size=len(code),sha=fp(code))
        stamp(rec)
        if ARGS and ARGS!='inspect':
            import atmosphere
            original=read(L/'WeatherInspect.json')['materials'][name]['sha']
            assert fp(code)==original
            patch=atmosphere.revision(name,code,ARGS)
            if patch!=code:
                n.modify();n.set_editor_property('code',patch)
                M.recompile_material(mat)
                assert A.save_loaded_asset(mat,False)
                rec['new']=fp(patch)
                f.with_suffix('.patched.hlsl').write_bytes(patch.encode('utf8'))
run(analyze)

