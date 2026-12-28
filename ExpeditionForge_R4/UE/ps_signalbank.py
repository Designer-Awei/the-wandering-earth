"""Station-only WAVs, bounded attenuation and phase-locked music loops."""
from core import *
ROOT=B/'StationMix';BANK=BASE+'/Audio/Perigee'
CUES={r['key']:r for r in read(ROOT/'Cues.json')}
NEAR=BANK+'/ATT_OR_Near';FAR=BANK+'/ATT_OR_Far';PASS=BANK+'/ATT_OR_Drive'
def clipkey(k):return BANK+'/'+CUES[k]['name']
def run():
    assert E==ROOT/'Stage/PolarShift_R4'
    result={}
    for key,row in CUES.items():
        f=ROOT/'Wav'/row['file'];name=row['name'];dest=BANK+'/'+name
        assert f.stem==name and name.startswith('S_OR_')and hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
        task=props(u.AssetImportTask(),filename=str(f),automated=True,destination_path=BANK,destination_name=name,save=False,replace_existing=True,replace_existing_settings=True)
        TOOLS.import_asset_tasks([task])
        obj=next(o for o in task.get_objects() if isinstance(o,u.SoundWave))
        props(obj,looping=row['loop'],priority=4. if row['bus']=='effects' else 1.23 if row['bus']=='score' else 1.)
        if row['loop']:props(obj,virtualization_mode=u.VirtualizationMode.PLAY_WHEN_SILENT)
        if hasattr(obj,'set_sound_asset_compression_type'):
            obj.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
        else:props(obj,sound_asset_compression_type=u.SoundAssetCompressionType.PCM)
        props(obj,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE)
        save(obj)
        assert obj.get_path_name().startswith(dest+'.')
        info={k:get(obj,k) for k in ('duration','num_channels','looping')}
        assert info['num_channels']==row['channels'] and info['looping']==row['loop'] and abs(info['duration']-row['seconds'])<.0001
        info.update(sha256=row['sha256'],virtual=str(get(obj,'virtualization_mode')),loading=str(get(obj,'loading_behavior')))
        result[key]=info
    for path,inner,outer in ((NEAR,1160.,10450.),(FAR,4800.,42500.),(PASS,3180.,9500.)):
        a=new(path,u.SoundAttenuation,u.SoundAttenuationFactory())
        s=get(a,'attenuation')
        props(s,attenuate=True,spatialize=True,attenuation_shape_extents=V(inner,0.,0.),falloff_distance=outer-inner)
        props(a,attenuation=s);save(a)
    return result
