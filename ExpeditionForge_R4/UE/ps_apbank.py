"""Imports the new battery sound bank without changing historical recordings or cue sheets."""
from core import *
ROOT=B/'Apogee';BANK=BASE+'/Audio/Apogee'
CUES={v['key']:v for v in read(ROOT/'Cues.json')}
def clipkey(k):return BANK+'/'+CUES[k]['name']
def run():
    assert E==ROOT/'Stage/PolarShift_R4'
    assert set(CUES)=={'Charge','Impact1','Heavy','RadioReady','Horizon',*('Fire'+str(i+1) for i in range(5))}
    report={}
    for key,row in CUES.items():
        if ARG.startswith('only_') and key not in ARG.split('_')[1:]:continue
        f=ROOT/'Wav'/row['file'];name=row['name'];ref=BANK+'/'+name
        assert f.stem==name and name.startswith('S_AP_') and hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
        a=props(u.AssetImportTask(),filename=str(f),automated=True,destination_path=BANK,destination_name=name,save=False,replace_existing=True,replace_existing_settings=True)
        TOOLS.import_asset_tasks([a])
        o=next(x for x in a.get_objects() if isinstance(x,u.SoundWave))
        props(o,looping=row['loop'],priority=1.49 if row['loop'] else 4.)
        if row['loop']:props(o,virtualization_mode=u.VirtualizationMode.PLAY_WHEN_SILENT)
        if hasattr(o,'set_sound_asset_compression_type'):o.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
        else:props(o,sound_asset_compression_type=u.SoundAssetCompressionType.PCM)
        props(o,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE)
        save(o)
        info={k:get(o,k) for k in ('duration','num_channels','looping')}
        assert info['num_channels']==row['channels'] and info['looping']==row['loop'] and abs(info['duration']-row['seconds'])<.0001 and o.get_path_name().startswith(ref+'.')
        info.update(sha256=row['sha256'])
        report[key]=info
    return report
