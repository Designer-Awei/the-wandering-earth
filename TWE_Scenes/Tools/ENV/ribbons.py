"""Geometric shear strips and scattering profiles in each local orbital frame."""
from surface import *
def profiles(a):
    field={'Turbulence':'T_SH_Field.png'}
    plasma=dict(field,Thickness='T_ORB_Shear_Mask.png')
    for key,scalar in [('Tidal',dict(Power=2.112)),('TidalSub',dict(Power=.61,Drift=-.0023)),('Tail',dict(Power=.724,Trail=1.)),('Spill',dict(Power=.392)),('SpillSub',dict(Power=.149)),('Escape',dict(Power=1.121)),('Transfer',dict(Power=.617)),('TransferThin',dict(Power=.245,Drift=-.0028))]:
        palette(key,'ffffff',0,1,1,shader='Stream',maps=plasma,scalar=scalar)
    for key,power,rgb in [('Fluorescence',.581,(.281,.569,.948)),('JovianGlow',.827,(1.,.517,.258)),('CoreGlow',3.32,(.321,.711,1.)),('EmberMoon',1.694,(.239,.717,1.))]:
        palette(key,'ffffff',0,1,1,shader='Stellar',maps=field,scalar={'Power':power},vector={'Hue':rgb})
    for key,glare,veil,source in [('Spectral',1.067,1.,(.894,.359,.254)),('Terrestrial',.044,1.067,(.33,.46,.81)),('Separation',.011,.151,(.34,.771,.442)),('Inside',.22,.756,(.861,-.422,.302))]:
        palette(key,'ffffff',0,.6,1,shader='Spectral',maps={'Field':'T_SH_Field.png'},scalar={'Glare':glare,'Veil':veil},vector={'GlareSource':source})
    palette('IonJet','ffffff',0,.5,1,shader='IonJet',maps=field,scalar={'Drift':-.142})
    m=Mesh()
    for th in angles(3):
        with m.at(rot(th*pi/tau)):
            m.card((0,0,-157.),(0,0,-68.),(0,42.33,0),'IonJet')
    a.one('Exhaust',m,tf((0,360,0)),sample=True,movable=True,shade=False,zone='Drive')
    m=Mesh()
    for th in angles(2):
        with m.at(rot(th*.5)):
            m.card((0,0,-124.),(0,0,-48.),(0,48.,0),'CoreGlow')
    m.card((0,0,-124.),(48.,0,0),(0,48.,0),'CoreGlow')
    a.one('DriveHalo',m,tf((0,360,0)),sample=True,movable=True,shade=False,zone='Drive')
def strip(m,A,B,up,w,c,slant=0.,curl=0.,du=0.,dv=0.,fade=0.,segments=32):
    a,b=V(A),V(B)
    # Intersect the photosphere below the visible limb to give spray a soft foot.
    d=b-a
    v=(V(up)-V(up).project(d)).normalized()
    n=d.normalized().cross(v)
    pts=[];faces=[];uvs=[]
    rows=9
    for j in range(segments+1):
        t=j/segments
        u=t*1.184-.142
        theta=slant+curl*u
        up1=v*cos(theta)+n*sin(theta)
        p=a+d*u+v*du*sin(pi*u)+n*dv*sin(2*pi*u)
        for i in range(rows+1):
            y=i/rows-.5
            pts.append(p+up1*w*y+n*w*y*y*.227)
            if i>=rows or j>=segments:continue
            q=j*(rows+1)+i
            faces.append((q,q+rows+1,q+rows+2,q+1))
            uvs.append([(t,.5+y),(t+1/segments,.5+y),(t+1/segments,.5+y+1/rows),(t,.5+y+1/rows)])
    m.add(pts,faces,c,uvs,True)
def arc_edge(center,radius,other):
    a=V(center)
    u=a.normalized()
    d=(V(other)-V(other).project(u)).normalized()
    sn=radius/a.length
    cs=sqrt(1.-sn*sn)
    return (u*cs+d*sn)*a.length*cs
def orbit_ribbons(a,earth,er,jove,jr):
    profiles(a)
    m=Mesh()
    x=(1836.,711.,-197.7);y=(1778.,151.,319.)
    strip(m,x,y,(0,1,1),398.,'Tidal',-.126,.49,5.,15.)
    strip(m,x,y,(.871,1,1),418.,'TidalSub',.264,-.318,-21.,24.)
    strip(m,(1413.,491.,289.),y,(0,0,1),71.,'Tail',.556,.468,12.,53.)
    a.one('Gyre',m,movable=True,sample=True,zone='Wheel',shade=False)
    m=Mesh()
    m.card((1759.,138.,334.),(0,-152.,0),(0,0,152.),'Fluorescence')
    m.card((1666.,614.,-154.),(0,-628.,0),(0,0,628.),'JovianGlow')
    a.one('Aureole',m,movable=True,sample=True,zone='Wheel',shade=False)
    m=Mesh()
    x=arc_edge(jove,jr*.978,earth)
    y=arc_edge(earth,er*.999,jove)
    up=V(earth).cross(V(jove)).normalized()
    strip(m,x,y,up,(x-y).length*.472,'Transfer',-.193,.411,114.,27.)
    strip(m,x,y,up,(x-y).length*.681,'TransferThin',.426,-.673,-126.,181.)
    a.one('Confluence',m,movable=True,shade=False)

def tendril(m,amp,depth,shift):
    # Slender, optically thin loop receding behind the Earth's night side.
    uv=[];pts=[];faces=[]; steps=94
    def point(t):
        a=1.123*t-.659
        scale=1.+.124*t
        ang=t*2.661
        return V((1652.+depth+181.*sin(1.19*ang),
                  -648.+152.*(1.-cos(ang)) - 231.*sin(ang)*(.722-.161*t),
                  -189.+229.*sin(ang*.637)+shift))
    for k in range(steps+1):
        t=k/steps
        tangent=(point(t+.002)-point(t-.002)).normalized()
        up=tangent.cross(V(X)).normalized()
        width=amp*(.713+.362*t)
        for s in both():pts.append(point(t)+s*width*up*.5)
        if k==steps:continue
        i=k*2
        faces.append((i,i+2,i+3,i+1))
        uv.append([(t,.0),((k+1)/steps,0.),((k+1)/steps,1.),(t,1.)])
    m.add(pts,faces,'Ejecta',uv,True)
def escape(a):
    # The same stream looks narrower in projection at the downstream spacecraft.
    plasma=P['Tidal']['maps']; field=P['EmberMoon']['maps']
    for k,flux,hot in [('Capture',4.481,.437),('Rarefied',1.783,.416),('Strike',13.261,.617)]:
        palette(k,'ffffff',0,.56,1,shader='Stream',maps=plasma,scalar=dict(Power=flux,Escape=hot,Drift=-.0041))
    for k,gain,rgb in [('VenusLight',4.3,(.391,.691,1.12)),('PlasmaBurst',2.218,(1.,.541,.261))]:
        palette(k,'ffffff',0,.5,1,shader='Stellar',maps=field,scalar=dict(Power=gain),vector={'Hue':rgb})
    m=Mesh()
    x=(1972.,-83.,9.);y=(1641.4,-665.4,-163.6)
    strip(m,x,y,Z,238.,'Capture',-.411,.743,2.,19.)
    strip(m,x,y,Z,327.,'Rarefied',.092,-.6,3.,29.)
    strip(m,(1943.,-13.,29.),(1613.,-455.,-138.),Z,461.,'Strike',-.324,.218,-1.,14.)
    # An ionized return arc bending out of the camera plane behind the planet.
    pts=[];fs=[];uv=[]
    for j in range(89):
        t=j/88.
        to=2.74*t
        p=V((1643.+202.*t,-669.-111.*sin(to)+t*t*332.,-160.+193.*sin(to*.698)))
        w=51.+t*15.
        for sign in both():
            pts.append(p+V((.0,.831*cos(to),.57*sin(to)))*w*.5*sign)
        if j:
            i=2*j
            fs.append((i-2,i,i+1,i-1))
            uv.append([((j-1)/88,0.),(t,0.),(t,1.),((j-1)/88,1.)])
    m.add(pts,fs,'Ejecta',uv,True)
    m.card((1639.,-671.,-153.),(0,-42.,0),(0,0,42.),'VenusLight')
    m.card((1901.,-119.,8.),(0,-418.,0),(0,0,241.),'PlasmaBurst')
    a.one('Fountain',m,movable=True,sample=True,zone='Close',shade=False)
def crisis(a):
    palette('CloudSea','ffffff',0,.6,1,shader='CloudSea',maps={'Vortex':'T_ORB_Vortex.jpg','Pearl':'T_ORB_Perijove.jpg','Map':'T_ORB_Jupiter.png'},scalar={'Flux':1.129})
    palette('Backscatter','ffffff',0,.6,1,shader='Spectral',maps={'Field':'T_SH_Field.png'},scalar={'Glare':.441,'Veil':2.247,'Amber':1.,'Print':1.},vector={'GlareSource':(.96,.218,.122)})
    for key in ('Jove','Aerosol'):
        palette('Peri'+key,'ffffff',0,.5,1,shader=key,maps=P[key]['maps'],scalar=dict(Flux=1.473,Encounter=1.,Limb=.921),vector={'Sun':(.637,.671,.391)})
    for key in ('Terra','Atmos','Cirrus'):
        palette('Dusk'+key,'ffffff',0,.5,1,shader=key,maps=P[key]['maps'],scalar=dict(SeaGain=1.673,Limb=3.83,Arc=1.,Deep=1.),vector={'Sun':(.292,.788,.498)})
    palette('Ignition','ffffff',0,.5,1,shader='Stream',maps=P['Tidal']['maps'],scalar=dict(Power=5.69,Escape=.464))
    palette('IgnitionSub','ffffff',0,.5,1,shader='Stream',maps=P['Tidal']['maps'],scalar=dict(Power=1.47,Escape=.493,Drift=-.0045))
    palette('BlueHot','ffffff',0,.5,1,shader='IonJet',maps=P['IonJet']['maps'],scalar=dict(Drift=-.161,Thrust=1.71))
    palette('Roche','ffffff',0,.5,1,shader='Stream',maps=P['Tidal']['maps'],scalar=dict(Power=.651,Escape=1.))
    palette('RocheSub','ffffff',0,.5,1,shader='Stream',maps=P['Tidal']['maps'],scalar=dict(Power=.261,Escape=1.,Drift=-.00324))
    palette('Ejecta','ffffff',0,.5,1,shader='Stream',maps=P['Tidal']['maps'],scalar=dict(Power=2.001,Trail=1.,Curl=1.))
    palette('TwilightField','ffffff',0,.5,1,shader='Field',maps=P['Field']['maps'],scalar=dict(StarPower=.793,Night=.912,DeepSpace=1.),vector={'Sun':(.857,.378,.334)})
    m=Mesh()
    x=(1906.,-51.,58.);y=(1650.,-658.,-195.)
    strip(m,x,y,Z,341.,'Roche',-.17,.533,-23.,41.)
    strip(m,x,y,Z,435.,'RocheSub',.291,-.41,-15.,-81.)
    tendril(m,104.,.0,.0)
    tendril(m,86.,47.,19.)
    m.card((1641.,-649.,-177.),(0,-114.,0),(0,0,114.),'EmberMoon')
    a.one('Torrent',m,movable=True,sample=True,zone='Close',shade=False)
