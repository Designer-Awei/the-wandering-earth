from ps_western import *
def run():
    out={k:addasset(k,False,ARG in ('all',k))for k in ['ShiftLever','SteadyGrip','TransitDesk']}
    assert 'Cherry'in out['ShiftLever'][0] and abs(out['ShiftLever'][2][2]-38.1)<.26,out
    assert abs(out['SteadyGrip'][2][2]-43.65)<.15,out
    out['intact']=fingerprint()
    return out

