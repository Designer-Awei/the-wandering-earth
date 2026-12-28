"""Minimum rendering prerequisite of the two SH07A meshes on UE 5.9.0.
Preserves all existing INI bytes, including the render and input policy.
The opt-in lives on the two BP_LFT_Traveller skeletal mesh components.
"""
from pathlib import Path
import sys,hashlib
H=Path(__file__).resolve().parents[1]
W=H.parents[1]
GAME=W/'PolarShift_R4'
TEMP=H/'Build/Sim'
BEFORE=H/'Rollback/Before_B4/PolarShift_R4'
INI=Path('Config/DefaultEngine.ini')
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def scoped(source):
    nl=b'\r\n'if b'\r\n'in source else b'\n'
    anchor=b'[/Script/Engine.RendererSettings]'+nl
    rows=[
        b'; UE 5.9.0 DX12. Keep inline skinning elsewhere, opt in on the two SH07A components.',
        b'r.SkinCache.CompileShaders=1',
        b'r.SkinCache.DefaultBehavior=0']
    assert source.count(anchor)==1 and b'SkinCache.' not in source
    return source.replace(anchor,anchor+nl.join(rows)+nl)
def install(root,write):
    path=root/INI
    assert root in (GAME,TEMP) and path.resolve()==path
    original=(BEFORE/INI).read_bytes()
    target=scoped(original)
    assert path.read_bytes()in (original,target)
    if write and path.read_bytes()!=target:path.write_bytes(target)
    assert path.read_bytes()==target
    print(path,digest(path))
if __name__=='__main__':
    where,act=sys.argv[1:]
    assert act in ('check','apply')
    install({'simulation':TEMP,'game':GAME}[where],act=='apply')

