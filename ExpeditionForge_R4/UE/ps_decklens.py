"""Read the dial centre and screen faces in the team's actual cab mesh."""
from core import *
def run():
    assets={}
    names=['Auxiliaries','CabFrame'] if ARG=='trim' else ['Console']
    for part in names:
        f=B/('Checks/ICE_'+part.lower()+'.obj')
        asset=load('/Game/TWE/Environment/ICE/SM_ICE_02_'+part,u.StaticMesh)
        a=props(u.AssetExportTask(),object=asset,filename=str(f),automated=True,prompt=False,selected=False,replace_identical=True)
        ok=u.Exporter.run_asset_export_task(a)
        assert ok and f.stat().st_size>0
        assets[part]=f.stat().st_size
    return assets
