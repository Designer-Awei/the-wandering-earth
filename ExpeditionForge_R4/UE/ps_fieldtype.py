"""One lossless UI atlas for both locally-owned chapter adapters."""
from ps_models import *
def run():
    assert W.name=='B5_Foundry' and E==W/'PolarShift_R4'
    f=B/'Art/Flight'
    keys=read(f/'Field.json')
    for group,count in [('Counter',7),('Count',6),('Digit',10),('Figure',10),('Hold',49)]:
        row=[keys[group+str(j)]['uv']for j in range(count)]
        u,v,w,h=row[0]
        cols=13 if group=='Hold'else count
        for j,(x,y,r,t) in enumerate(row):
            assert (x,y,r,t)==(u+(j%cols)*(w+4./2048),v+(j//cols)*(h+4./2048),w,h)
    plate=tex('T_PS_Field',f,'ui',GAME,True)
    save(props(plate,never_stream=True))
    return dict(sheet=plate.get_path_name(),slots=len(keys),buttons=[v['verb']for v in keys.values()if 'key'in v])
