"""Only this kit, radio card, two depth-tested edge lights, directional hit pulse, and PA recordings."""
from ps_models import *
from ps_audio import SFX
FLIGHT=B/'Art/Flight'
SPEAKER=B/'SoundLab/Cockpit'
def material(friendly):
    sh=Shader('PS_'+('EscortEdge'if friendly else'ContactEdge'))
    props(sh.obj,blend_mode=u.BlendMode.BLEND_ADDITIVE,two_sided=False,
          shading_model=u.MaterialShadingModel.MSM_UNLIT,disable_depth_test=False,
          used_with_skeletal_mesh=True,enable_responsive_aa=True)
    hue=(.021,.537,.946) if friendly else (1.,.076,.019)
    edge=sh.node('Fresnel',-1024,-42,exponent=3.3,base_reflect_fraction=.015)
    pigment=sh.node('Constant3Vector',-1024,181,constant=u.LinearColor(*hue,1.))
    light=sh.mul(pigment,edge,-654,-36)
    stable=sh.input(light,sh.node('EyeAdaptationInverse',-404,-37),'')
    sh.use(stable,'EMISSIVE_COLOR')
    # Fade extremely close contacts to keep backlit suits legible. Retain the base PBR shading.
    z=sh.node('PixelDepth',-1157,472)
    cl=sh.input(sh.mul(z,.00298,-908,477),sh.node('Saturate',-682,549),'')
    sh.use(sh.mul(cl,.714 if friendly else .812,-485,473),'OPACITY')
    TES.recompile_material(sh.obj)
    return sh.done()
def sound(file):
    task=props(u.AssetImportTask(),filename=str(file),automated=True,destination_path=SFX,destination_name=file.stem,
       save=False,replace_existing=True,replace_existing_settings=True)
    TOOLS.import_asset_tasks([task])
    wave=next(x for x in task.get_objects()if isinstance(x,u.SoundWave))
    props(wave,looping=False,priority=3.61)
    wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
    props(wave,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE)
    save(wave)
    return dict(asset=wave.get_path_name(),duration=get(wave,'duration'),channels=get(wave,'num_channels'),
        sha=hashlib.sha256(file.read_bytes()).hexdigest())
def run():
    ui=tex('T_PS_Response',FLIGHT,'ui',GAME,True)
    edges=[material(k)for k in (False,True)]
    safety=read(SPEAKER/'Safety.json')
    waves=[sound(SPEAKER/safety['file'])]
    assert waves[0]['sha']==safety['sha256']and abs(waves[0]['duration']-safety['seconds'])<.0001
    for path in ('S_PS_Reel22.wav','S_PS_DentD.wav','S_PS_DentV.wav'):
        if (SPEAKER/path).is_file():waves.append(sound(SPEAKER/path))
    return dict(ui=ui.get_path_name(),edge=[a.get_path_name()for a in edges],voice=waves)
