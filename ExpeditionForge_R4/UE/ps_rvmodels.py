"""Check FBX against the baked centimetre manifests, one main material per hull plus status lights."""
from ps_models import *
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    pack=read(B/'Data/Geo/Models.json')
    out={}
    for name,meta in pack.items():
        if not name.startswith('SM_PS_RV'):continue
        target=MODELS+'/'+name
        if ARG and ARG not in ('refresh','missing','all') and name[6:] not in ARG.split('_'):continue
        if ARG=='missing'and AS.does_asset_exist(target):continue
        out[name]=static(name,meta,ARG!='missing')
        log(name+' '+str(meta['triangles'])+' tri')
    return out

