"""Import the native HUD texture once for both of the project's HUD classes."""
from ps_models import *
def run():
    sheet=B/'Art/Flight'
    assert len(read(sheet/'engraved.json'))>=160
    dst=tex('T_PS_Instrument',sheet,'ui',GAME,True)
    if ARG=='wayfinding':
        tex('T_PS_Folio',sheet,'ui',GAME,True)
        tex('T_PS_Console',B/'Art/Visor','ui',GAME,True)
    if ARG=='plate':
        for n in ('Response','Guide','Folio'):
            tex('T_PS_'+n,sheet,'ui',GAME,True)
    return {'texture':dst.get_path_name(),'slots':len(read(sheet/'engraved.json'))}
