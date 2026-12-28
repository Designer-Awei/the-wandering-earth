"""Curate unmodified full-resolution game-view screenshots as review evidence."""
from run_lift import *
import shutil,struct
PROJECT=E/'Docs'
DIR=PROJECT/'Frames'
REV=B/'Ground/B4/Game/B4Final04'
NATIVE=REV/'AMix04'
PHOTO=REV/'AHigh04'
BYWAY=REV/'BMix04'
SIDE=[2,7,8,9,14,19,20]
def make():
    trace=read(NATIVE/'audit.json')
    assert trace['summary']=={'passed':25,'failed':0,'untested':0}
    assert trace['mode']=='-game' and read(NATIVE/'launch.json')['graphics']=='D3D12'
    for game in (NATIVE,BYWAY):
        proof=read(game/'GameEvidence.json')
        assert proof['mixer'] and not proof['delta']and not proof['tests']['failed'] and proof['before']
    assert (BYWAY/'PhotoIndex.json').is_file() and len(read(BYWAY/'PhotoIndex.json')['files'])==21
    shots=sorted(NATIVE.glob('User/Saved/Screenshots/WindowsEditor/A*.png'))
    assert len(shots)==13
    assert (PHOTO/'journey.json').is_file()
    manifest={}
    old=read(PROOF/'Stills.json')if(PROOF/'Stills.json').is_file()else {}
    archive=PROOF/'Stills_02.json'
    if old and not archive.exists():write(archive,old)
    DIR.mkdir(exist_ok=True)
    def save_file(f,source,key):
        assert f.is_file()
        w,h=struct.unpack('>II',f.read_bytes()[16:24])
        assert (w,h)==(1920,1080)
        p=DIR/f.name
        assert p.resolve().parent==DIR
        if p.exists():
            if digest(p)!=digest(f):
                assert not p.is_symlink() and p.stat().st_nlink==1 and p.name in old
                v=old[p.name]
                orig=B/v['source']
                assert orig.resolve().is_relative_to(B/'Ground/B4/Game')
                assert orig.is_file() and digest(orig)==v['sha256']==digest(p)
                shutil.copyfile(f,p)
        else:shutil.copyfile(f,p)
        assert digest(p)==digest(f)
        manifest[f.name]=dict(file=p.relative_to(PROJECT).as_posix(),shot=key,sample=source,bytes=f.stat().st_size,width=w,height=h,sha256=digest(p),source=f.relative_to(B).as_posix())
    for n,f in enumerate(shots,1):
        assert f.stem.startswith('A%02d_'%n)
        save_file(f,NATIVE.name,n)
    if (PHOTO/'journey.json').exists():
        detail=read(PHOTO/'journey.json')
        assert all(detail['checks'].values())and not detail['rc']
        for name in sys.argv[1:]:
            owner=REV/'ACabin04' if name=='FaceC' else PHOTO
            capture=detail if owner==PHOTO else read(owner/'journey.json')
            assert all(capture['checks'].values()) and not capture['rc'] and name in capture['visuals']
            t=capture['visuals'][name]
            f=owner/t['image']
            assert digest(f)==t['sha256']
            save_file(f,owner.name,t)
    for n in SIDE:
        t=next(t for t in read(BYWAY/'PhotoIndex.json')['files'] if t['label'].startswith('B%02d_'%n))
        f=BYWAY/t['file']
        assert digest(f)==t['sha256']
        save_file(f,BYWAY.name,t)
    assert len(manifest)==20+len(SIDE) and frozenset(manifest)==frozenset(q.name for q in DIR.glob('*.png'))
    write(PROOF/'Stills.json',manifest)
    print('Stills',len(manifest),'MB',round(sum(v['bytes'] for v in manifest.values())/1.e6,1))
if __name__=='__main__':make()

