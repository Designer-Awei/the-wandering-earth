"""Original modular polar station. All coordinates cm. Bevels, rails, painted lanes and physical panels."""
from hardkit import *
def clipped(rx,ry,c=5.3):
    return [(-rx,-ry+c),(-rx+c,-ry),(rx-c,-ry),(rx,-ry+c),(rx,ry-c),(rx-c,ry),(-rx+c,ry),(-rx,ry-c)]
def placard(m,p,name,w=166.,h=77.,rim='char'):
    x,y,z=p
    m.box(p,(6,w+12,h+12),rim,1.95)
    m.box((x-3.1,y,z),(1.,w+3.,h+3.),'black',.37)
    m.plaque((x-3.68,y,z),(0,w,0),(0,0,h),name)
    for j in (-1,1):
        for i in (-1,1):m.bolt((x-3.11,y+j*(w/2+3.2),z+i*(h/2+2.7)),'x',1.03)
def floor():
    # One 4 m service module subdivided into rolled plates and a drainage joint.
    m=Model('Deck');b=m.box;pc=m.prism
    b((0.,0.,-7.3),(400.,400.,6.1),'mute')
    for i in (-1,1):
        for j in (-1,1):
            x=i*99.9;y=j*104.7
            pc((x,y,-2.45),clipped(99.4,94.68,7.25),4.9,'slate'if i!=j else'matte',.65,'z')
            for s in (-1,1):
                b((x+s*91.74,y,.019),(1.39,143.38,.086),'char')
                for g in (-1,1):
                    b((x+s*88.7,y+g*84.,.031),(8.6,4.44,.28),'steel',.105)
                    m.bolt((x+s*88.7,y+g*84.,.26),'z',1.61,'char')
            for k in range(4):
                b((x+j*78.,y-i*(64.-k*9.7),.08),(6.,4.15,.16),'grip',.071,(0,0,-18.))
            for s in (-1,1):
                b((x-61*s,y+s*88.7,.04),(36.,1.7,.136),'smoke')
        b((0.,i*8.54,-1.7),(399.87,2.29,3.46),'edge',.41)
        b((0.,i*6.41,-2.04),(399.87,1.71,3.86),'mute')
    for j in range(-28,29):b((j*7.,0,-2.25),(3.08,13.22,4.32),'char',.46,s=1)
    for x in (-141.,144.):
        b((x,0,-1.36),(40.,12.,2.64),'steel',.33)
        b((x,0,.0),(32.,6.81,.86),'coal',.27)
        b((x,0,.421),(28.,3.18,.17),'aqua')
    m.commit()
def guides():
    for j,k in enumerate(['Jump','Low','Run']):
        m=Model('Line'+k);b=m.box
        col=['warning','teal','chalk'][j]
        for s in [-1,1]:
            y=s*178.
            b((0.,y,.44),(399.8,6.32,.175),col)
            b((0.,y+s*7.57,.47),(399.9,2.82,.179),'chalk')
            for i in range(5):
                b((80*i-152.,y+15.*s,.48),(36.,3.5,.18),'chalk')
                b((80*i-152.,y-12.*s,.45),(4.6,7.56,.185),'coal')
            for x in (-111.,111.):
                b((x,y+17.3*s,.9),(58.,8.,1.7),'char',.403)
                b((x,y+17.3*s,1.8),(47.,4.3,.41),'lemon'if j==0 else'ice',.155)
        for x in [-130.,-95.,-60.]:
            for s in (-1.,1.):b((x,s*22.,.458),(9.86,47.,.186),col,0.,(0.,0.,s*25.))
        m.commit()
    for k in ['Jump','Low','Run','Base']:
        m=Model('Tile'+k)
        m.box((0.,0.,.55),(104.,208.,.47),'coal',.19)
        m.plaque((0.,0.,.887),(0.,191.4,0.),(95.7,0.,0.),k)
        m.commit()
def barrier():
    m=Model('Hurdle');b=m.box;c=m.cyl
    b((0,0,23.2),(62.,392.,46.4),'char',3.75)
    b((0,0,45.6),(65.,393.,11.1),'warning',1.31)
    for side in (-1,1):
        y=side*196.
        b((0,y,26.),(66.,20.,52.),'grip',3.2)
        b((0,y,26.),(69.,12.5,46.),'steel',2.4)
        for i in (-1.,1.):
            b((i*32.,y,26.),(5.5,11.7,29.8),'coal',1.29)
            b((i*34.72,y,26.),(1.31,5.37,23.21),'lemon',.51)
        b((0,side*134.,16.7),(64.,106.,25.),'orange',1.43)
        for j in range(7):
            for i in [-1,1]:
                b((i*32.1,side*(90.+j*14.47),17.1),(.74,7.,22.7),'carbon',.211,(-side*23.,0.,0.))
        b((0.,side*132.,50.7),(39.,94.,1.37),'coal',.31)
        for z in range(10):b((0.,side*(91.+9.2*z),51.17),(34.,5.4,.864),'steel',.23)
    placard(m,(-29.,0,22.3),'Jump',74.,29.)
    for i in range(-5,6):b((0,i*12.,51.04),(41.,8.41,1.6),'tire',.51)
    m.commit()
    m=Model('Tunnel');b=m.box;c=m.cyl
    b((0,0,177.),(258.,419.,54.),'char',4.3)
    for y in (-85.,85.):
        b((0.,y,151.),(204.,142.,3.86),'slate',1.7)
        b((0.,y,149.97),(102.,7.,1.16),'light',.48)
    for j in [-1,1]:
        y=192.*j
        b((0.,y,81.),(260.,35.,162.),'blue',4.11)
        b((0.,y,12.),(262.,38.,24.),'grip',1.97)
        for x in [-114.,0.,114.]:
            b((x,y,87.),(31.74,39.,167.),'steel',2.91)
            b((x,y-j*17.35,79.),(24.,6.5,112.),'char',1.21)
            for z in range(4):b((x,y-j*20.94,28.+z*31.),(7.6,1.27,23.),'ice',.38)
        for i in [-1,1]:
            b((131.*i,y,78.),(5.85,32.,108.),'shell',1.62)
            b((134.*i,y,81.),(1.03,8.,83.),'teal',.41)
            for z in (31.,127.):m.bolt((134.71*i,y,z),'x',3.)
        b((0.,j*112.,181.),(262.,112.,43.),'teal',2.25)
        for s in [-1,1]:
            for z in range(6):b((131.18*s,j*(69.+17.38*z),174.),(1.15,8.21,25.45),'shell',.412,(j*-23.,0.,0.))
            b((130.*s,j*111.,154.),(2.81,107.,6.86),'ice',.71)
    b((0.,0.,207.),(257.,398.,12.),'steel',3.22)
    for x in range(-5,6):b((x*20.,0.,212.74),(12.57,374.,1.91),'grip',.84)
    placard(m,(-128.,0.,179.),'Low',92.,42.)
    m.commit()
def run():
    floor();guides();barrier()

