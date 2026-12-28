from b4_numeric import *
from b4_skin import *
from b4_field import field
from b4_sections import HARD,sections,points
def getfield(n):
    return field('SuitTapeL'if n=='SuitTapeR'else n)
@functools.cache
def baseline_rows():return read(GEO/'base30.json')
def hard(row,names=HARD):
    return {n:(getfield(n),location(n,row))for n in names}
def metrics(p,idx=340,pitch=.01,names=HARD,overview=False):
    s=sampled(pitch)
    v=s.pose(p)
    a=hard(baseline_rows()[idx],names)
    for n,(field,M)in a.items():
        d=field.query(v,M)*1.e3
        print(n,'min',round(float(d.min()),1),'negative',sum(d<0))
        for k,i in sorted(s.index.items()):
            if k.endswith('_r')and n in ['Gimbal','SeatTag','LiftBar']:continue
            j=i[d[i].argmin()]
            if d[j]<1.5:print(' ',k,s.project[j],sum(d[i]<0),round(float(d[j]),1),np.round(v[j]*SWAP*100,1))
def visual(p,tag='01',idx=340):
    r=baseline_rows()[idx]
    points0=list(draw(p))+list(points(HARD,r,.006))
    sections(points0,'yz',[0,13,18,23,29,34],[-33,-14,73,112],IMG/(tag+'_YZ.png'),4,1.4)
    sections(points0,'xy',[15,24,27,35,40,49,57,64,71],[-47,-22,47,57],IMG/(tag+'_XY.png'),4,1.5)
if __name__=='__main__':
    p=baseline();metrics(p)
    visual(p)

