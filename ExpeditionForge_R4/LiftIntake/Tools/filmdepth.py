"""An isolated second pass for the orbital sky during the final camera pullback."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
def build(d):
    assert SITE=='matte' and ROOT==H/'Build/Depth' and W.name=='B5_Local'
    api=u.MaterialEditingLibrary
    key='/Game/Offline/M_InFocus'
    if not A.does_asset_exist(key):
        m=TOOLS.create_asset('M_InFocus','/Game/Offline',u.Material,u.MaterialFactoryNew())
    else:
        m=asset(key);api.delete_all_material_expressions(m)
    m.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_POST_PROCESS,
        blendable_location=u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING,blendable_priority=700))
    def node(k,x,y,**opts):
        n=api.create_material_expression(m,getattr(u,'MaterialExpression'+k),x,y)
        n.set_editor_properties(opts);return n
    scene=node('SceneTexture',-1056,0,scene_texture_id=u.SceneTextureId.PPI_SCENE_DEPTH)
    depth=node('ComponentMask',-832,0,r=True,g=False,b=False,a=False)
    assert api.connect_material_expressions(scene,'',depth,'')
    cut=node('Constant',-822,187,r=40000.)
    dif=node('Subtract',-594,14)
    assert api.connect_material_expressions(cut,'',dif,'A') and api.connect_material_expressions(depth,'',dif,'B')
    fade=node('Multiply',-403,12,const_b=.0001)
    assert api.connect_material_expressions(dif,'',fade,'A')
    matt=node('Saturate',-198,12)
    assert api.connect_material_expressions(fade,'',matt,'')
    assert api.connect_material_property(matt,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    if GPU:api.recompile_material(m)
    assert A.save_loaded_asset(m,only_if_is_dirty=False)
    assert LEVEL.load_level(LFT)
    a=next((a for a in ACT.get_all_level_actors() if a.get_actor_label()=='Expiry'),None)
    if not a:a=ACT.spawn_actor_from_class(u.PostProcessVolume,V(0.,0.,5500.))
    a.set_actor_label('Expiry')
    a.set_editor_properties(dict(unbound=True,priority=1200.))
    opt=a.get_editor_property('settings')
    item=u.WeightedBlendable()
    item.set_editor_properties(dict(weight=1.,object=m))
    bag=u.WeightedBlendables()
    bag.set_editor_property('array',[item])
    opt.set_editor_property('weighted_blendables',bag)
    a.set_editor_property('settings',opt)
    assert LEVEL.save_current_level()
    d.update(material=path(m),actor=path(a),distance_cm=[30000,40000])
run(build)
