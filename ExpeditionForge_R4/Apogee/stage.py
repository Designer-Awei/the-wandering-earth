"""R4 / Station 07. Five-charge rail battery. Isolated working tree and snapshot."""
import sys,os,subprocess,hashlib,shutil,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from host import B,E,digest,read,write
S=HERE/'Stage'/E.name
SAFE=HERE/'Previous'
INDEX=SAFE/'Inventory.json'
def files(p):
    for part in ('Content','Config','Docs','Credits','.'):
        for f in sorted((p/part).glob('*' if part=='.' else '**/*')):
            if f.is_file():yield f.relative_to(p).as_posix()
def snapshot(p):return {k:digest(p/k) for k in files(p)}
def saves():return {p.name:digest(p)for p in (E/'Saved/SaveGames').glob('*.sav')}
def backup():
    assert not INDEX.exists()
    scripts={}
    for f in [B/'host.py',*sorted((B/'UE').glob('*.py')),*sorted((B/'Bastion').glob('*.py')),*sorted((B/'Bastion/Optics').glob('*')),*sorted((B/'Data/Logic').glob('*.source.txt'))]:
        relative=f.relative_to(B);dst=SAFE/relative
        if not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dst)
        assert digest(f)==digest(dst)
        scripts[relative.as_posix()]=digest(f)
    write(SAFE/'Sources.json',scripts)
    print('Preserved',len(scripts),'sources',flush=True)
    originals={};save=saves()
    for name in files(E):
        f=E/name
        originals[name]=digest(f)
        for dest in [SAFE/E.name/name,S/name]:
            if not dest.exists():
                dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,dest)
            assert digest(dest)==originals[name],name
    write(INDEX,dict(files=originals,save=save))
    print(len(originals),'files staged')
if __name__=='__main__':backup()
