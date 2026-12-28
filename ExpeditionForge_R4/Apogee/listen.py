"""Review copies. The level comparison stays sample-for-sample with the UE masters."""
from master import *
OUT=D/'Preview'
OUT.mkdir(exist_ok=True)
def checked(tag):
    r,f,x=loadrec(tag);report=load_json(D/'Analysis'/(tag+'.json'))
    assert all(r['assertions'].values()) and report['hash']==hexsum(f)
    assert report['mix']['full_scale_count']==0 and report['mix']['dBTP']<0
    return report,r,x
def edge(x,fadein=.027,fadeout=.105):
    x=x.copy()
    for n,z in ((N(fadein),x),(N(fadeout),x[::-1])):
        z[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
    return x
