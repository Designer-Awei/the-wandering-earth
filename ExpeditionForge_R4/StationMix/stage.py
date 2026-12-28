"""Work on a private edition of the current project. Retain pre-pass sources and original assets."""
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
def snapshot(p):return {key:digest(p/key) for key in files(p)}
def freeze():
    assert not INDEX.exists() and not S.exists()
    base={}
    for key in files(E):
        src=E/key
        base[key]=digest(src)
        for dest in (S/key,SAFE/E.name/key):
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dest)
            assert digest(dest)==base[key]
    for p in (B/'UE').glob('*.py'):
        to=SAFE/'UE'/p.name
        to.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,to)
    write(INDEX,dict(files=base,save={q.name:digest(q) for q in (E/'Saved/SaveGames').glob('*.sav')}))
    print(len(base),'files, staged and backed up')
if __name__=='__main__':freeze()
