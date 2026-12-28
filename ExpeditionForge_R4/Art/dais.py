"""Braced lever and the adjacent, optional observation console."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import *
def brace():
    tube((0.,0.,.21825),.0196,.4365,'Graphite','Z',64)
    for z,r,d,m in [(0.,.049,.022,'Jet'),(.015,.044,.013,'Nickel'),(.034,.036,.028,'Steel'),
            (.049,.025,.009,'Ochre'),(.068,.022,.023,'Rubber'),(.416,.0225,.013,'Ochre'),(.428,.022,.016,'Nickel')]:
        tube((0.,0.,z),r,d,m,'Z',28)
    for k in range(4):
        a=k*pi*.5;tube((.035*cos(a),.035*sin(a),.023),.0054,.006,'Jet','Z',6)
    for k in range(5):
        tube((.0,.0,.082+.011*k),.0201,.0021,'Tar','Z',32,0.)
    for h in [-1.,1.]:
        steel((-.0003,.0193*h,.233),(.004,.00083,.128),'Steel',0.)
    return finish('SteadyGrip')
def astro():
    for h in [-1.,1.]:
        y=h*.856
        steel((.082,y,.431),(.453,.236,.842),'Graphite',.043)
        steel((-.096,y,.467),(.116,.254,.711),'Steel',.036)
        steel((-.132,y,.466),(.061,.186,.534),'Jet')
        for k in range(12):
            steel((-.164,y,.265+k*.034),(.013,.159,.011),'Nickel',.003)
        for v in [-.181,.283]:
            tube((v,y,.066),.059,.132,'Tar')
            tube((v,y,.016),.069,.031,'Nickel')
        steel((0.,y,.124),(.56,.331,.074),'Steel')
        for j in range(3):
            t=.0384*j
            trace([(.31,y+.04,.925),(.413,y+t,.635),(.329,y+.018+t,.409),(.275,y+t-.097,.227)],.013 if j else .018,'Orange'if j==1 else'Rubber',True)
    steel((.0,.0,.862),(.764,2.268,.194),'Jet',.055)
    steel((.0,.0,.913),(.795,2.31,.079),'Steel',.041)
    steel((-.042,.0,.947),(.574,2.13,.035),'Graphite')
    steel((-.371,.0,.927),(.088,2.091,.062),'Rubber')
    for i in range(4):
        y=(-1.5+i)*.523
        steel((-.152,y,.972),(.294,.496,.028),'Jet',.012)
        for j in range(4):
            z=.035*j-.253
            for l in range(5):
                steel((z,y-.187+l*.049,.994),(.029,.043,.018),'Ochre' if l==3 and i==1 else'Lead',.004)
            steel((z,y+.084,.993),(.023,.042,.014),'White',.004)
        tube((-.134,y+.151,1.019),.049,.079,'Tar')
        tube((-.134,y+.151,1.059),.044,.01,'Nickel')
        steel((-.153,y+.151,1.065),(.023,.004,.005),'Honey')
        for n in range(3):
            steel((-.077,y-.148+n*.065,.998),(.021,.052,.008),'Signal'if n==1 else'BlueHot')
    steel((.233,.0,1.379),(.168,2.188,.891),'Steel',.042)
    steel((.141,.0,1.384),(.069,2.067,.766),'Jet',.023)
    steel((.102,.0,1.382),(.014,1.942,.691),'BlackGlass',.012)
    # The display sits behind the service rail. A log-spaced chart is legible during a walk-by.
    for n in range(5):
        w=.103+.082*n
        trace([(.089,-.246+w*cos(i*.0816),1.349+w*.617*sin(i*.0816))for i in range(79)],.00146 if n>0 else .0024,'BlueHot' if n<1 else 'Steel')
    for n in range(4):
        a=-.75+n*.516
        trace([(.086,-.246+t*cos(a),1.349+t*.64*sin(a))for t in (.037,.50)],.00164,'Nickel')
    for n in range(3):
        pts=[]
        for j in range(43):
            u=j/42.;pts.append((.081,-.464+.988*u,1.31+.213*sin(u*2.486+n*.26)-n*.082))
        trace(pts,.00346,'Honey' if n==0 else'BlueHot')
        tube(pts[-1],.011,.004,'IceLine','X',18,0.)
    text('航 程 调 度',-.761,1.628,.042,.32,'IceLine',.084)
    text('VECTOR   /   07',-.761,1.557,.022,.32,'White',.084)
    for i in range(3):
        text('0'+str(i+1),.659,1.507-i*.152,.051,.095,'IceLine',.084)
        for j in range(8):
            steel((.083,.74+j*.017,1.502-i*.152),(.004,.011,.017+.021*abs(cos(.734*j+i*2.))),'Honey'if i==0 else'BlueHot',.0006)
    for h in [-1,1]:
        y=1.077*h
        for z in [1.061,1.696]:
            steel((.069,y,z),(.195,.119,.084),'Graphite')
            tube((-.023,y,z),.018,.017,'Nickel','X',8)
        tube((-.016,y,1.381),.024,.644,'Ochre','Z',24)
    return finish('TransitDesk')
a=brace();a.location=(-.274,.385,0.)
d=astro()
seal('HorizonConsole')

