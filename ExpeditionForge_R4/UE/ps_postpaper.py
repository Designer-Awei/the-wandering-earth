"""A display dedicated to the player's photograph at the return collar."""
from ps_models import *
def run():
    sh=Shader('PS_Postcard')
    props(sh.obj,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    samp=sh.node('TextureSampleParameter2D',-730,48,parameter_name='Photograph',texture=load(MODELS+'/Astronomy/SkyBlueMarble'),sampler_type=S.SAMPLERTYPE_COLOR)
    # Allow the hall's bright satin-metal floor and the EV lock's luminaires to set exposure.
    # No additional film-grain pass and no baked graphic marks over the stored picture.
    output=sh.mul(samp,2.186,-380,48)
    sh.use(output,'EMISSIVE_COLOR')
    out=sh.done()
    return dict(path=out.get_path_name(),plane=load('/Engine/BasicShapes/Plane').get_path_name(),group=propertyset(out,'shading_model blend_mode'))
