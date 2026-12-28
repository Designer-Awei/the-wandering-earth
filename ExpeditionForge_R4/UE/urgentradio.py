"""Import only the approved B5 bay or cargo cues, before compiling the pilot."""
from core import *
from ps_audio import SFX

NAMES=('VoiceBaseAlert','Reel21','VoiceTakeover','VoiceFrontReady','VoiceFrontFlank','FrontPulseBed')
HAUL=('VoiceHaulIn','HaulLift','VoiceHaulDone','Reel21')

def install(names=NAMES):
    return _install(names,NAMES,'Mix.json','Waves')

def install_haul(names=HAUL):
    return _install(names,HAUL,'Haul.json','Haul')

def install_bed():
    return _install(('RaiderBed',),('RaiderBed',),'Bay.json','Bay')

def _install(names,allowed,json_file,folder):
    assert W.name=='B5_Horizon' and E==W/'PolarShift_R4'
    if isinstance(names,str):names=(names,)
    assert names and set(names)<=set(allowed),names
    dest=B/'Radio'
    manifest=read(dest/json_file)['prints']
    assert set(manifest)==set(allowed)
    paths={k:dest/folder/('S_PS_'+k+'.wav') for k in names}
    # Keep the post-delivery dialogue on fresh installs and manual reimports.
    if 'Reel21' in names and (dest/'Haul.json').is_file():
        manifest['Reel21']=read(dest/'Haul.json')['prints']['Reel21']
        paths['Reel21']=dest/'Haul'/'S_PS_Reel21.wav'
    for k,f in paths.items():
        assert hashlib.sha256(f.read_bytes()).hexdigest()==manifest[k]['sha256'],f
    report={}
    for k,f in paths.items():
        row=manifest[k]
        imp=props(u.AssetImportTask(),filename=str(f),automated=True,destination_path=SFX,
                  destination_name=f.stem,save=False,replace_existing=True)
        TOOLS.import_asset_tasks([imp])
        wave=next(x for x in imp.get_objects() if isinstance(x,u.SoundWave))
        assert wave.get_path_name().split('.')[0]==SFX+'/'+f.stem,wave
        props(wave,looping=row['loop'])
        save(wave)
        report[k]=propertyset(wave,'duration num_channels looping')
        report[k]['source_sha256']=row['sha256']
        assert abs(float(get(wave,'duration'))-row['seconds'])<.001,(k,report[k])
        assert get(wave,'looping')==row['loop']
    record=dest/'Imported.json'
    history=read(record) if record.exists() else {}
    history.update(report)
    dump(record,history)
    return report

def run():
    return install()
