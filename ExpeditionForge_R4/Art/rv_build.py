"""Blender entry. -- shape RVNeedle... or -- export RVNeedle..."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rv_forge as rv
def makers():return {**{k:(lambda k=k:rv.limb(k)) for k in rv.CUTTER},'RVBurntPod':rv.manifold,'RVFoil':rv.crushed,'RVNeedle':rv.interceptor,'RVPiercer':rv.launchboat,'RVHook':rv.escort,'RVPilotWing':rv.arrow,'RVSpear':lambda:rv.gunship(True),'RVGalley':rv.gunship,**{k:(lambda k=k:rv.panel(k)) for k in rv.FRACTURE},'RVHusk':rv.slag,'RVCinders':rv.sparks,'RVHeart':lambda:rv.satellite(True),'RVCoil':rv.satellite}
cmd,*want=sys.argv[sys.argv.index('--')+1:]
if not want:want=list(makers())
if cmd=='shape':
    for k in want:
        model=makers()[k]();assert model.name=='SM_PS_'+k,(k,model.name)
        model.commit()
else:
    assert cmd=='export',cmd
    rv.export(['SM_PS_'+k for k in want])

