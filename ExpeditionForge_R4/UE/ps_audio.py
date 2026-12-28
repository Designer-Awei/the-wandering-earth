from core import *
SFX=BASE+'/Audio'
def tone(k):return SFX+'/S_PS_'+k
def pressure():
    return ([a+b+c for a in ('Lux','Ion')for b in 'DV' for c in ('1','2','3','4','Off','Bed')]
        +['Spark'+x+str(i) for x in 'DV'for i in range(1,4)]
        +'JetOn JetBed JetOff JetBrake SuitKnock SuitFold'.split())
def run():
    report={}
    for file in sorted((B/'Art/Sound').glob('*.wav')):
        assetname=SFX+'/'+file.stem
        fresh=file.stem[5:].startswith(('Reel','Voice','AscentBed','HaulerBed','ReactorBed','WhiteoutBed','RumbleBed','Wipe','Ratchet','Impulse','OnTrack'))
        update=(ARG=='pressure' and file.stem[5:] in pressure() or ARG=='journey' and fresh or ARG=='walk' and file.stem[5:].startswith(('Tread','Surge')) or ARG and ARG not in ('journey','pressure','walk'))
        if AS.does_asset_exist(assetname) and not update:obj=load(assetname,u.SoundWave)
        else:
            imp=props(u.AssetImportTask(),filename=str(file),automated=True,destination_path=SFX,destination_name=file.stem,save=False,replace_existing=True)
            TOOLS.import_asset_tasks([imp])
            obj=next(o for o in imp.get_objects() if isinstance(o,u.SoundWave))
            props(obj,looping=file.stem.endswith(('Hangar','Pressure','Vector','Rail','Bed')))
            save(obj)
        report[file.stem]=propertyset(obj,'duration num_channels looping')
    expected=set('S_PS_'+k for k in pressure())
    assert len(report)>=60 and expected<=set(report),(len(report),expected-set(report))
    return report
