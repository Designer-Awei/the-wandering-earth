"""Game-ready, local 48 kHz contact transducers and positional EVA bursts."""
from core import *
AUD=BASE+'/Audio/Bastion'
SOURCE=B/'Bastion/Sound'
def run():
    ledger={}
    for row in read(SOURCE/'Cues.json')+[c for c in read(SOURCE/'RadioCues.json')if c['key'] in ('RadioReady','RadioCount')]:
        path=SOURCE/('Radio'if row['group']=='radio'else 'Wav')/row['file'];name=row['name'];ref=AUD+'/'+name
        assert path.is_file()and path.stem==name and name.startswith('S_BS_')
        if AS.does_asset_exist(ref) and not (ARG=='refresh'or row['key']==ARG):
            obj=load(ref,u.SoundWave)
        else:
            task=props(u.AssetImportTask(),filename=str(path),automated=True,destination_path=AUD,destination_name=name,save=False,replace_existing=True,replace_existing_settings=True)
            TOOLS.import_asset_tasks([task])
            obj=next(a for a in task.get_objects() if isinstance(a,u.SoundWave))
            props(obj,looping=row['loop'])
            save(obj)
        info={k:get(obj,k)for k in ('duration','num_channels','looping')}
        assert info['looping']==row['loop'] and info['num_channels']==row['channels'] and abs(info['duration']-row['seconds'])<.03
        info['digest']=hashlib.sha256(path.read_bytes()).hexdigest()
        ledger[row['key']]=info
    return ledger
