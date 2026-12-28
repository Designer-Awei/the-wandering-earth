"""Payload station parts for the second and third chapters. PBR hard surfaces using the shared swatch set."""
from hardkit import *
from station import placard
def ringstud(m,x,z,y,r,count=16,size=3):
    for i in range(count):
        a=(i+.5)*tau/count
        m.bolt((x,y+r*sin(a),z+r*cos(a)),'x',size)
def section():
    m=Model('Hub');b=m.box;c=m.cyl
    c((0,0,0),'x',178.,548.,'smoke',32,2.)
    for j in range(16):
        a=j*22.5;sa=sin(rad(a));ca=cos(rad(a));rot=(-a,0.,0.)
        def box(x,s,z,d,k,bv=.0):
            b((x,s*ca+z*sa,z*ca-s*sa),d,k,bv,rot)
        for i in range(4):
            x=(i-1.5)*123.
            box(x,0,179,(120.54,68.7,8.8),['shell','chalk','cream','shell'][(i+(j//3))%4],1.19)
            box(x,0,184.38,(114.9,63.7,2.7),'chalk' if (j+i+1)%3 else 'shell',.95)
            for p in [-1,1]:
                box(x+p*51,0,185.7,(5.3,49.,1.9),'slate',.38)
                for u in [-1,1]:box(x+p*48,u*23,186.1,(9.2,4.21,1.53),'char')
            if i==j%4:
                box(x,-21.,186.,(63.,7.5,2.27),'orange',.59)
                box(x,12.5,186.,(55.,13.4,3.56),'grip',.62)
                for l in range(5):box(x+10*l-20.,12.5,188.,(5.51,9.8,2.1),'steel')
        for x in (-253,253):
            box(x,0,180,(11.,68.,16.),'steel',1.4)
            box(x,0,190,(8.,40.,9.4),'carbon',1.64)
            if j%2==0:box(x,0,195,(5.,26.,3.1),'light' if x<0 else 'warmled',.79)
        if j%3==0:
            box(0,0,195,(133.,51.,17.6),'grip',2.2)
            box(0,0,205,(129.,43.,5.1),'slate',1.2)
            for k in range(11):box(10.*k-50.,0,209.,(7.2,28.,4.6),'carbon')
    for x in (-249.,-121.,0.,121.,249.):
        m.band((x,0,0),'x',179.,192.,9.46,'edge',32,1.28)
        m.band((x,0,0),'x',189.4,194.,4.7,'orange'if x==0. else 'grip',32,.74)
    for side in [-1,1]:
        c((side*276.,0,0),'x',179,33,'steel',24,4.)
        m.band((side*294.,0,0),'x',135.,164.,13.,'cream',32,2.)
        m.band((side*300.,0,0),'x',140.,151.,5.,'warning',32,.89)
        m.band((side*301.,0,0),'x',81.,95.,23.,'char',24,1.7)
        m.band((side*310.,0,0),'x',68.,76.,9.,'brass',28,1.)
        c((side*305.,0,0),'x',63.,19.,'slate',24,2.78)
        ringstud(m,side*303.,0.,0.,122.,16,4.16)
        for j in range(8):
            a=j*45.
            b((side*316.,56.*sin(rad(a)),56.*cos(rad(a))),(5.,29.,4.54),'light' if j%2==0 else 'orange',.88,(-a,0,0))
        for j in [-1,1]:
            a=89. if j==1 else 269.
            m.tube([(-255.,j*185.,side*24.),(-218.,j*202.,side*26.),(198.,j*202.,side*26.),(225.,j*196.,side*26.),(238.,j*186.,side*26.)],5.,'edge',12)
            for x in range(-180,201,61):b((x,j*195.,side*25.),(9.,26.,16.),'char',1.35)
    m.commit()
def strut():
    m=Model('Span');b=m.box;c=m.cyl
    for s in [-1,1]:
        for h in [-1,1]:
            b((0.,s*47.,h*47.),(600.,8.8,8.8),'edge',1.2)
            b((0.,s*46.,h*46.),(600.,5.,12.4),'shell')
        c((0.,0.,s*21.),'x',16.,598.,'char',12)
    for j in range(7):
        x=j*100.-300.
        for s in [-1,1]:
            b((x,s*44.,0.),(8.3,7.,99.),'slate',.83)
            b((x,0.,46.*s),(8.3,99.,7.),'slate',.83)
            if j<6:
                sign=1. if j%2 else -1.
                m.span((x,s*46.,47.*sign),(x+100.,s*46.,-47.*sign),6.24,6.24,'chalk')
                m.span((x,47.*sign,s*46.),(x+100.,-47.*sign,s*46.),5.38,5.38,'cream')
            if j in (0,3,6):
                b((x,s*52.,0.),(14.,9.,92.),'orange',1.07)
                b((x,s*57.,0.),(9.,3.,36.),'carbon')
                b((x,s*59.,0.),(5.3,2.,28.),'light')
    m.commit()
def panel():
    m=Model('Wing');b=m.box
    b((0,0,0),(617,984,7.),'carbon',2.)
    for s in [-1.,1.]:
        b((s*310.,0,0),(8.1,1001.,16.64),'edge',.92)
        b((0,s*496.,0),(627.,8.1,16.12),'slate',1.)
        b((s*315.,0,0),(3.64,978.,4.35),'brass')
        for j in [-1,0,1]:b((s*309.,j*478.,0),(18.,21.,24.),'shell',1.18)
        for j in range(9):
            y=-489.+j*122.25
            b((0.,y,0),(613.,4.1,12.76),'steel')
            if j==8:continue
            for i in range(6):
                x=102.*(i-2.5)
                b((x,y+61.125,s*4.9),(99.12,116.56,3.13),'blue' if (i+j)%3 else 'smoke',.51)
                for a in (-1,1):
                    b((x+a*24.6,y+61.125,s*6.76),(47.31,115.6,1.43),'carbon')
                    b((x+a*24.6,y+61.125,s*7.61),(1.1,115.3,.39),'blue')
                b((x,y+61.125,s*7.38),(1.,115.,.36),'brass')
            for k in range(1,9):b((0,y+13.57*k,s*7.73),(609.,.83,.38),'smoke'if k!=5 else 'blue')
        for i in [-204.,0.,204.]:b((i,0,s*8.7),(3.81,987.,3.56),'steel')
    b((0.,0.,0.),(20.,1001.,28.),'char',1.37)
    m.commit()
def junction():
    m=Model('Pier');b=m.box;c=m.cyl
    b((0,0,0),(179.,177.,181.),'slate',16.4,s=3)
    for i in [-1,1]:
        for axisname,vec in [('x',(1,0,0)),('y',(0,1,0)),('z',(0,0,1))]:
            d=C(vec)*i
            for size,depth,w,col in [(92.,79.,33.,'steel'),(87.,95.,11.,'shell'),(78.,102.,14.,'char'),(61.,107.,16.,'orange'),(49.,117.,11.,'steel')]:
                c(d*depth,axisname,size,w,col,12,1.59)
            m.band(d*124.,axisname,32.,46.,6.,'coal',16,.72)
            m.band(d*128.,axisname,35.,39.,3.,'light',24,.4)
    m.commit()
def run():
    section();strut();panel();junction()

