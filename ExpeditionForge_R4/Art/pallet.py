from hardkit import *
from station import placard,clipped
def cargo():
    m=Model('Locker');b=m.box
    b((0,0,14),(214,238,22),'grip',4.)
    b((0,0,79),(204,224,111),'steel',5.)
    for j in (-1,1):
        b((0,0,75.+j*61.),(214.,236.,16.1),'slate',1.91)
        b((109*j,0.,72.),(2.4,183.,72.),'char',1.16)
        for k in range(-3,4):
            b((105*j,29.*k,73.5),(7.,22.42,98.),'shell' if k!=0 else 'orange',1.94)
            b((109*j,29.*k,73.5),(2.7,12.,85.),'slate',.98)
        b((109.2*j,0,78.),(2.6,102.,36.),'mute',.64)
        m.plaque((110.67*j,0,78.),(0,-66*j,0),(0,0,33.),'Docking')
        for i in (-1,1):
            x=i*97.;y=j*107.
            b((x,y,75.),(22.,22.,149.),'cream',2.4)
            b((x,y,76.),(24.,24.,17.),'orange',1.33)
            for z in [12.6,135.8]:
                b((x,y,z),(26.,28.,22.),'coal',2.5)
                m.bolt((i*110.51,y,z),'x',4.)
                m.bolt((x,j*121.58,z),'y',4.)
            m.tube([(68*i,119.*j,94.),(75*i,122.*j,88.),(75*i,122.*j,72.),(66*i,116.*j,65.)],2.21,'edge',12)
        b((0,116.*j,75.),(168.,9.,108.),'shell',2.23)
        for k in range(-5,6):
            b((k*14.,120.5*j,77.),(9.,4.76,86.),'smoke',1.71)
        b((0,121.3*j,74.),(104.,4.,48.),'grip',.62)
        m.plaque((0,123.55*j,74.),(90.*j,0,0),(0,0,45.),'Field'if 'Field'in marks else 'FIELD')
        b((0,121.3*j,105.),(104.,4.,9.),'orange',.53)
        for k in range(8):b((k*11.44-40.,j*123.38,105.),(6.17,.54,8.5),'char',.12,(0,23.,0.))
    m.prism((0,0,143.8),clipped(86.,93.,12.),9.,'steel',1.05,'z')
    m.prism((0,0,148.4),clipped(76.,84.,10.),3.,'cream',1.,'z')
    for i in [-1,1]:b((69.*i,0,149.92),(6.,156.,.5),'orange')
    m.commit()
def track():
    m=Model('Rail');b=m.box
    b((0,0,.44),(400.,177.,.78),'mute')
    for i in (-1,1):
        b((0,56.5*i,.87),(400.,17.,1.2),'steel')
        b((0,56.5*i,1.51),(400.,7.,.37),'edge')
        b((0,83.1*i,1.17),(400.,6.,.72),'warning')
        for j in range(20):
            x=-190.+20.*j
            for sign in [-1,1]:
                b((x,sign*23.,1.01),(14.4,42.,1.23),'char')
            b((x,i*74.,1.03),(8.74,12.,.93),'orange' if j%5 else 'steel',.23,(0,0,32.))
        for j in [-1,0,1]:
            b((j*128.,112.*i,1.23),(86.,13.,2.33),'carbon',.9)
            b((j*128.,112.*i,2.53),(78.,5.,.76),'warmled',.23)
    m.commit()
def sign():
    for k,v in [('BaseCamp','Transfer'),('Lab','Docking'),('North','Cross'),('Dark','Burn'),('Bright','Poles')]:
        m=Model('Call'+k);placard(m,(0.,0.,0.),v,236.,117.,'slate')
        for j in (-1,1):
            m.box((-4.,125.*j,0),(10.,7.,118.),'coal',1.)
            m.box((-9.32,125.*j,0),(2.,4.1,100.),'light',.43)
            m.box((4.,78.*j,39.),(15.,11.,88.),'steel',.97)
        m.commit()
def conduit():
    m=Model('Conduit');b=m.box;c=m.cyl
    for j in [-1,1]:
        c((0.,0.,j*32.),'x',23.,400.,'shell'if j>0 else'slate',20,1.46)
        c((0.,32.,j*12.),'x',10.,400.,'edge',12)
        for x in (-166.,-25.,172.):
            c((x,0.,j*32.),'x',28.,16.,'char',20,1.)
            c((x,0.,j*32.),'x',29.,9.,'orange',20,.84)
            b((x,-18.,0.),(13.,27.,107.),'tire',1.35)
    m.commit()
def run():
    cargo();track();sign();conduit()

