"""ICE-09. Local wheel spray that steers but never rolls. Stamp mesh for the world-space track buffer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freight import *
def snow_feedback():
    a=Asset('ICE-09','Environments','Slush')
    palette('WheelMist','bcc5ce',0,.6,shader='WheelMist',scalar={'Speed':0.,'Slip':0.,'Water':.173,'Density':.866},maps={'Field':'T_SH_Field.png'})
    palette('Groove','67747e',0,.64,shader='Groove',scalar={'Compaction':.773,'Wetness':.429},maps={'Field':'T_ICE_Field.png'})
    m=Mesh()
    rng=random.Random(170682)
    # A seed for each moving sheet, powder bank and thrown chunk. UV values
    # are small integers; all four corners store the same motion parameters.
    for i in range(119):
        kind=0 if i<33 else 1 if i<73 else 2
        size=[rng.uniform(.168,.334),rng.uniform(.012,.056),rng.uniform(.009,.031)][kind]
        x=rng.uniform(-.227,.034);side=1 if i%2 else -1
        y=side*rng.uniform(.346,.588)
        z=size*.54+.026
        v=2*(i//2);u=2*(kind*2+int(side>0))
        w=[size*1.861,size*1.214,size*1.381][kind]
        heading=i*2.39994
        m.card((x,y,z),(w*cos(heading),w*sin(heading),.041*w),(.062*size,-.134*size,size*.776),'WheelMist',(u,v,u+1,v+1))
    a.part('Contact',m,sockets={'Touch':[0.,0.,0.]})
    for j,x in enumerate(AXLES):
        for side in both():
            key=f'{j+1:02d}_'+('L' if side>0 else 'R')
            a.instance('Contact',tr((x,side*TRACK,-.004)),'Mist_'+key,shade=False,movable=True,sample=True,zone='Steer',steer='Steer_'+key)
    m=Mesh()
    # Four inclined tread repeats per tile. Pivot at the trace. Local X leads.
    m.card((0.,0.,.006),(.76782,0.,0.),(0.,1.317,0.),'Groove')
    a.one('Stamp',m,tr((-.38,TRACK,-.004)),sample=True,zone='Rut',shade=False,movable=True)
    a.finish()
if __name__=='__main__':snow_feedback();save_palette()
