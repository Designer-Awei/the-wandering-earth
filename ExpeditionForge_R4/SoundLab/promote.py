"""Copy only checked bounces out of SoundLab; importing packages is intentionally separate."""
from bench import *
import fnmatch
def promote(masks,source=D/'Tests/Stage'):
    records=[]
    for f in sorted((source/'Info').glob('*.json')):
        if not any(fnmatch.fnmatchcase(f.stem,pat)for pat in masks):continue
        row=json.loads(f.read_text('utf8'))
        assert f.stem==row['key']and row['file']=='S_PS_'+f.stem+'.wav'
        src=source/row['file']
        dst=S/src.name
        assert dst.resolve().is_relative_to(S)
        assert hashlib.sha256(src.read_bytes()).hexdigest()==row['sha256']
        info=sf.info(str(src))
        assert info.samplerate==SR and info.subtype=='PCM_16'
        assert info.channels==row['channels'] and info.frames==row['frames']
        if row['key'] in OLD:assert info.channels==int(OLD[f.stem]['ch'])
        assert row['dBTP']<=-.96
        meta=D/'Index/Delivered'/f.name
        records.append((f,src,dst,meta))
    if not records:raise RuntimeError(masks)
    for f,src,dst,meta in records:
        if not(dst.exists()and dst.read_bytes()==src.read_bytes()):
            staging=D/'Temp'/('delivery-'+dst.name)
            staging.write_bytes(src.read_bytes())
            staging.replace(dst)
        assert dst.read_bytes()==src.read_bytes()
        meta.parent.mkdir(parents=True,exist_ok=True)
        meta.write_bytes(f.read_bytes())
    print('Verified and released',len(records),'assets',masks)
if __name__=='__main__':promote(sys.argv[1:])
