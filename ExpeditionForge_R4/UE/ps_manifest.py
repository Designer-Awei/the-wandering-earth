from ps_western import *
def run():
    out={k:addasset(k,False,ARG in ('all',k))for k in ('Lander','Spreader')}
    print(out)
    assert abs(out['Lander'][1][0]+96.18)<.17 and abs(out['Lander'][2][2]-132.4)<.41,out
    out['intact']=fingerprint();return out
