"""Standalone forge using the R4 helmet/rail enamel stack and a private bake directory."""
from host import *
from rv_workshop import go
import finish as b
root=B/'Bastion'
b.F=root/'Foundry'; b.G=b.F/'Geometry';b.sb.D=b.F;b.sb.C=b.G
def bake():
    cmd=[BL,'--background','--factory-startup','--threads','3','--python-exit-code','8','--python',root/'shipyard.py','--']
    go('BS_kit',cmd+['geometry'])
    for f in sorted(b.G.glob('SM_PS_RVBS*.npz')):b.process(f.stem)
    go('BS_ship',cmd+['fbx'])
    print({k:x['triangles']for k,x in read(b.G/'Models.json').items()})
if __name__=='__main__':bake()
