from ps_models import *
def run():
    out={}
    for k,col in [('Rival',(.171,.212,.256)),('RivalHead',(.184,.206,.233))]:
        shader=Shader.__new__(Shader);shader.obj=load(MAT+'/M_PS_'+k)
        a=TES.get_material_property_input_node(shader.obj,MP.MP_BASE_COLOR)
        tint=next((n for n in TES.get_inputs_for_material_expression(shader.obj,a)if isinstance(n,u.MaterialExpressionVectorParameter)),None)
        assert tint
        props(tint,default_value=u.LinearColor(*col,1.))
        rim=TES.get_material_property_input_node(shader.obj,MP.MP_EMISSIVE_COLOR)
        if not isinstance(rim,u.MaterialExpressionMultiply):
            fr=shader.node('Fresnel',140,1370,exponent=3.24,base_reflect_fraction=.018)
            blue=shader.node('Constant3Vector',362,1568,constant=u.LinearColor(.049,.078,.103,1.))
            shader.use(shader.mul(fr,blue,685,1404),'EMISSIVE_COLOR')
        out[k]=str(get(tint,'default_value'));shader.done()
    return out
