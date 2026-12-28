"""Construct two private probes under RigLab/B4, using ordinary copies only.
No physical asset name changes. Never overwrite a pre-existing package.
"""
from pathlib import Path
import hashlib,sys,shutil,json
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent
H=Q.parent;B=H.parent;W=B.parent
X=H/'Sandbox/ExpeditionForge_R4';Y=X.parent/'PolarShift_R4'
Z=B/'LiftIntake/Baseline/B4_SpaceElevator'
P=Q/'Probe/B4_SpaceElevator'
N=Q/'Lab';D=N/'ExpeditionForge_R4';J=N/'PolarShift_R4';T=D/'UE'
PROJ={'raw':P/'TWE.uproject','sh':J/'PolarShift.uproject'}
assert Q.name=='B4'and H.name=='RigLab' and B.name=='ExpeditionForge_R4'
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def mkdir(p):
    assert p.resolve().is_relative_to(Q)
    p.mkdir(parents=True,exist_ok=True)
def copy(src,dst):
    assert not src.resolve().is_relative_to(Q) and dst.resolve().is_relative_to(Q)
    rows=[]
    files=sorted(p for p in src.rglob('*')if p.is_file()) if src.is_dir()else [src]
    for p in files:
        assert p.resolve().is_relative_to(src.resolve())and not p.is_symlink()
        rel=p.relative_to(src);out=dst/rel
        assert out.resolve().is_relative_to(Q)
        if any(n in ('Saved','Intermediate','__pycache__')for n in rel.parts) or p.suffix in ('.pyc','.sav','.log','.bak'):continue
        sig=digest(p)
        if not out.exists():
            mkdir(out.parent);shutil.copy2(p,out)
        if p.name=='core.py' and dst==T:
            text0=p.read_text('utf8')
            text1=text0.replace("LAB=W.parents[2]/'CharacterLab/Iteration/V2'","LAB=W.parents[3]/'CharacterLab/Iteration/V2'")
            assert 'LAB=W.parents[3]'in text1
            if out.read_text('utf8')==text0:out.write_text(text1,'utf8')
            assert out.read_text('utf8')==text1
        else:assert digest(out)==sig,(rel,'non-identical package conflict')
        assert out.stat().st_nlink==1 and not out.samefile(p)
        rows.append(((p.relative_to(B)if p.is_relative_to(B)else p.relative_to(W)).as_posix(),out.relative_to(Q).as_posix(),out.stat().st_size,digest(out)))
    print('COPIED',dst.relative_to(Q),len(rows),sum(x[2]for x in rows),flush=True)
    return rows
def workspace():
    for p in [Q/'Scripts',Q/'Reports',Q/'Evidence',Q/'Logs',Q/'Geometry',Q/'Actions',Q/'Modules',D/'Checks']:mkdir(p)
    raw=copy(Z,P)
    assert len(raw)==435
    sh=[]
    for a,b in [(Y/'Config',J/'Config'),(Y/'PolarShift.uproject',J/'PolarShift.uproject'),(X/'UE',T),
                (Y/'Content/Polar',J/'Content/Polar'),(Y/'Content/TWE/Characters',J/'Content/TWE/Characters'),
                (Y/'Content/TWE/Environment/SH',J/'Content/TWE/Environment/SH'),(Z/'Content',J/'Content')]:
        sh.extend(copy(a,b))
    (Q/'Reports/Workspace.json').write_text(json.dumps(dict(raw=raw,sh=sh),ensure_ascii=False,indent=1),'utf8')
    for p in PROJ.values():
        assert p.is_file() and json.loads(p.read_text('utf8'))['EngineAssociation']=='5.9'
if __name__=='__main__':workspace()
