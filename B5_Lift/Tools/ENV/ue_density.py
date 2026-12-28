"""Turn the transport slices into UE's native 3-D resource. No atlas in the render path."""
from ue_assets import *

FIELDS=('T_LFT_Convection.png','T_LFT_WeatherFront.jpg','T_LFT_WeatherCells.jpg','T_LFT_RegionalRock.jpg')

def build_volume(tx):
    source=tx[FIELDS[0]]
    f=BASE/'Resources/Textures/ENV'/FIELDS[0]
    name='V_LFT_Convection'
    stamp=dirty(f,TEX+'/'+name,'convection-volume-1')
    v=make(name,TEX,u.VolumeTexture,u.VolumeTextureFactory)
    if stamp:
        v.set_editor_property('Source2DTexture',source)
        v.set_editor_properties(dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,
             never_stream=True,mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE))
        save(v)
    xy=(v.get_editor_property('Source2DTileSizeX'),v.get_editor_property('Source2DTileSizeY'))
    if xy!=(256,256):raise RuntimeError('Expected a 256^3 field. Got tiles '+str(xy))
    if stamp:stamp()
    u.log('TWE_DENSITY '+str(xy)+' '+str(v))
    tx['Convection3D']=v
    return v
