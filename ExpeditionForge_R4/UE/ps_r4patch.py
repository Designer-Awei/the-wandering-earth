"""Additional caption and chapter-only sound imports for the B5 Horizon work copy."""
from ps_models import *
def run():
    assert W.name=='B5_Horizon' and E==W/'PolarShift_R4'
    report={}
    if ARG not in ('audio','haul'):
        sheet=tex('T_PS_Landing',B/'Art/Flight','ui',GAME,True)
        report['sheet']=sheet.get_path_name()
    if ARG in ('haul','finish'):
        import urgentradio
        report['delivery']=urgentradio.install_haul()
    elif ARG!='caption':
        import urgentradio
        report['audio']=urgentradio.install()
    return report
