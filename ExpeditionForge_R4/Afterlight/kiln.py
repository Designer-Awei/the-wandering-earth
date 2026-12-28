"""Station 07 overpressure stack. The built structure is axial, with nine ganged manifolds."""
from cast import *
from works import cage,metering
def polar(rad,a,z):return v(rad*cos(a),rad*sin(a),z)
def rim(kit,r,z,w,depth,mat,n=216):
    kit.cyl((0.,0.,z),r,depth,mat,None,n,inner=(r-w)/r)
def heavy(pal):
    k=Kit(pal);rn=np.random.default_rng(40257);R=rn.uniform;pick=rn.choice
    # Collar, footwall and annular plenum
    k.cyl((0,0,969),925,1938,'ColdSteel',seg=144,top=.641)
    k.cyl((0,0,2020),599,402,'Black',seg=144,top=1.112)
    for j,z in enumerate([130,167,429,602,990,1228,1529,1814,1854,1921,1958,2094,2182,2218,2232]):
        a=(925-331*min(z/1938,1))+27+max(z-1938,0)*.28
        rim(k,a,z,68,[33,15,29,28][j%4],['Steel','Black','ColdSteel'][j%3])
    for j in range(90):
        a=tau*j/90;M=rz(a)
        def part(x,y,z,dx,dy,dz,mat):k.box(M@v(x,y,z),(dx,dy,dz),mat,M)
        for lower,upper in zip((180,433,619,999,1250,1556),(384,581,956,1198,1510,1798)):
            b=925-331*lower/1938;t=925-331*upper/1938
            k.beam(polar(b,a,lower),polar(t,a,upper),29.,'ColdSteel',29.)
            k.beam(polar(b+15,a,lower),polar(t+15,a,upper),10.,pick(['Steel','Black','Steel','Orange']),15.)
            for j0 in range(4):
                f=(j0+.5)*.25;w=mix(b,t,f);z=mix(lower,upper,f)
                part(w+21,-9,z,6,6,13,'Black')
                part(w+24,11,z,7,4,19,pick(['Steel','ColdSteel','Black']))
                part(w+27,0,z-10,10,30,3,pick(['Black','ColdSteel','Steel']))
                if R()<.32:part(w+33,-7,z-8,2,5,1.4,'Sodium')
            k.tube(polar(b+23,a,lower),polar(t+23,a,upper),R(2.,6.),'Brass' if j%11==3 else 'Black')
        part(642,0,2011,91,35,204,'Steel'if j%3 else'ColdSteel')
        part(702,0,2148,55,39,117,'ColdSteel')
        for h in range(3):part(732,0,2108+h*25,6,25,11,'Black')
        for z in (1815,1958,2176):
            part(737 if z>1900 else 646,0,z,8,5,3,'Sodium' if j%4 else 'Warning')
    for j in range(18):
        a=tau*j/18;M=rz(a)
        def part(x,y,z,dx,dy,dz,mat):k.box(M@v(x,y,z),(dx,dy,dz),mat,M)
        for s in (-1,1):
            k.beam(M@v(1630,67*s,10),M@v(614,62*s,1858),87.,'Steel',64.)
            k.beam(M@v(1680,67*s,10),M@v(659,64*s,1836),14.,'Orange'if j%2 else 'ColdSteel',39.)
            k.tube(M@v(1580,96*s,10),M@v(589,96*s,1836),12.,'Black')
            for n in range(6):
                x=1618-n*167
                k.beam(M@v(x,46*s,n*302+48),M@v(x-475,46*s,n*302+160),56.,'ColdSteel',59.)
                k.beam(M@v(x-55,55*s,n*302+84),M@v(x-408,55*s,n*302-143),31.,'Steel',27.)
                part(x+32,62*s,n*302+20,54,53,25,'Steel')
                part(x+66,85*s,n*302+26,4,9,6,'Warning')
        part(708,0,1857,199,127,122,'Black')
        for i in range(23):
            z=R(1800.,1922.)
            part(805,R(-54.,54.),z,R(5,15),R(5,26),R(4,12),pick(['ColdSteel','Steel','Black','ColdSteel']))
        for i in range(28):
            z=52.+i*63.2;x=1630.-(z-10.)*.55
            for sign in (-1.,1.):
                part(x+44,sign*66,z,38.,102.,4.1,'ColdSteel')
                part(x+67,sign*58,z+7.,4.,68.,2.6,'Black')
                if i%5==2:part(x+69,sign*61,z+3.,3.,11.,2.,'Sodium')
                part(x+59,sign*37,z+21.,9.,8.,18.,'Steel')
                if i%7==3:
                    part(x+89,sign*59,z+17.,56.,96.,3.5,'Steel')
                    part(x+118,sign*65,z+24.,4.,80.,9.,'ColdSteel')
                    part(x+120,sign*75,z+29.,4.,12.,2.,'Warning')
            if i%3==1:k.beam(M@v(x+87,-62,z),M@v(x+57,62,z+59),12.,'ColdSteel')
        part(696,0,1950,162,140,52,'Steel')
        for i in range(14):
            r=R(650.,775.);h=R(14.,75.)
            part(r,R(-62,62),1972+h*.5,R(4,24),R(5,22),h,pick(['Brass','Steel','ColdSteel']))
        for x in [695,728,759]:
            k.cyl(M@v(x,-37,2014),12,98,'Steel',seg=12)
            k.cyl(M@v(x,-37,2064),9,2,'Sodium',seg=12)
    return assemble(k.get(),cage(pal))
def crown(pal):
    k=Kit(pal);rn=np.random.default_rng(475);R=rn.uniform;pick=rn.choice
    # Grid reflectors and nine split, water-cooled feeds
    for j in range(9):
        a=tau*(j+.5)/9;M=rz(a)
        def part(x,y,z,dx,dy,dz,mat):k.box(M@v(x,y,z),(dx,dy,dz),mat,M)
        for y in (-132,132):
            k.beam(M@v(716,y,2118),M@v(781,y,2440),37,'Steel',48)
            k.beam(M@v(732,y,2127),M@v(799,y,2444),9,'Orange',23)
            k.tube(M@v(765,y,2301),M@v(808,y,2466),4,'Black')
            part(767,y,2415,76,52,13,'Black')
            part(780,y,2444,55,33,10,'Steel')
            k.cyl(M@v(794,y,2454),3.3,8,'Warning',seg=10)
            for s0 in (-1,1):
                part(770,y+23*s0,2409,84,3,6,'Steel')
                k.beam(M@v(819,y+23*s0,2409),M@v(767,y+23*s0,2304),4,'Black')
                k.beam(M@v(751,y+23*s0,2311),M@v(774,y+23*s0,2428),6.4,'Black')
                k.beam(M@v(743,y+26*s0,2391),M@v(803,y+26*s0,2432),3.2,'Steel')
                k.tube(M@v(810,y+11*s0,2422),M@v(811,y+11*s0,2485),1.1,'ColdSteel',7)
                part(810,y+11*s0,2472,5.5,3.2,18.,'Black')
                k.tube(M@v(811,y+11*s0,2486),M@v(811,y+11*s0,2488),2.,'Warning',7)
                k.beam(M@v(748,y+16*s0,2472),M@v(680,y+7*s0,2310),1.85,'Black')
                k.beam(M@v(749,y+16*s0,2475),M@v(784,y-6*s0,2433),2.,'Steel')
            for j0 in range(15):
                height=R(3,18)
                part(R(753,803),y+R(-14,14),2446+height*.5,R(3,9),R(1.8,8),height,pick(['ColdSteel','Steel','Black','Orange']))
            for z0 in np.arange(2248.,2413.,12.5):
                part(748+(z0-2260)*.17,y,z0,38,55,2.9,'ColdSteel')
                part(773+(z0-2260)*.17,y,z0,7,32,5.2,'Black')
                part(726+(z0-2260)*.17,y,z0,6,38,2,'Steel')
                if R()<.25:part(722+(z0-2260)*.17,y,z0,2,11,2,'Sodium')
            for z in (2259,2281,2310,2336,2366,2411):
                part(766+(z-2282)*.19,y,z,9,24,5,'ColdSteel')
            for u in (-1,1):
                k.beam(M@v(720,y+u*17,2258),M@v(561,y+u*1,2361),9.,'Black',6.4)
        part(704,0,2170,82,274,61,'Black')
        part(696,0,2223,76,271,27,'Steel')
        for y in np.linspace(-108,108,13):
            r=R(636,732);h=R(34,125)
            part(r,y,2222+h*.5,20,R(8,21),h,'ColdSteel')
            part(r,y,2224+h,21,13,5,pick(['Steel','Bone','ColdSteel','Orange']))
            part(r+12,y,2222+h*.6,5,8,h*.55,'Black')
            if R()<.58:part(r+15,y,2223+h*.8,2,6,3,'Sodium')
        part(379,0,2242,604,64,36,'Black')
        part(357,0,2263,550,37,9,'Hot')
        part(357,0,2269,550,8,8,'Silk')
        for s in (-1,1):
            k.tube(M@v(104,s*37,2243),M@v(678,s*37,2243),7.,'Steel')
            part(389,s*34,2260,546,5,7,'Hot')
            for z in range(15):
                part(137+z*35,s*43,2258,21,13,18,'ColdSteel')
                part(137+z*35,s*47,2267,7.,9.,2.,'Sodium')
                part(137+z*35,s*24,2270,27,8,14,'Steel')
                k.beam(M@v(113+z*35,s*18,2270),M@v(147+z*35,s*36,2270),4,'Black')
                if z%3==0:part(147+z*35,0,2277,3.7,64,2.8,'Black')
        for i in range(10):
            angle=a+tau/9*(i+.5)/10
            m=rz(angle)
            for r in (218.,373.,497.,594.):
                k.box(m@v(r,0.,2236.),(77.,r*.053,21.),pick(['Black','Brass','ColdSteel']),m)
                k.box(m@v(r,0.,2249.),(R(16.,52.),r*.009,4.),pick(['Hot','Black','Sodium','Steel']),m)
                for j0 in range(5):
                    hh=R(5.,42.)
                    x=r+R(-66,62);y=R(-.028,.028)*r
                    k.box(m@v(x,y,2240+hh*.5),(R(4.,14.),R(3.,8.),hh),pick(['Black','ColdSteel','Steel','Brass']),m)
                    if R()<.2:k.box(m@v(x,y,2242+hh),(5.,3.,2.),'Sodium',m)
    for i in range(45):
        rr=191+i*10.;rim(k,rr,2227.+sin(rr*.13)*4.,7.,11.,'Sodium'if i%11==0 else'ColdSteel',128)
    for i in range(11):
        rr=161.-i*10.8;rim(k,rr,2260.+i*4.,8.6,64.,'Hot'if i%3==2 else 'ColdSteel')
    for j in range(72):
        a=tau*j/72;ma=rz(a)
        k.box(polar(115.,a,2294.),(73.,7.,12.),'Hot' if j%4==2 else'Black',ma)
        k.box(polar(153.,a,2300.),(29.,7.,R(24.,57.)),'Steel',ma)
        k.box(polar(168.,a,2311.),(4.,7.,12.),'Sodium',ma)
        k.box(polar(704.,a,2247.),(32.,46.,33.),'Steel',ma)
        if not j%2:
            k.tube(polar(644.,a,2227.),polar(621.,a,2357.),3.9,'Sodium')
    k.cyl((0,0,2290),64.,37.,'Hot',seg=96)
    rim(k,621.,2251.,4.,24.,'Hot')
    rim(k,692.,2230.,35.,69.,'Black')
    return assemble(k.get(),metering(pal))
class Kiln:
    # A continuous radial rise and bank around one pressure stack.
    def __init__(self,r):
        self.r=r
        self.base=r.add(heavy(r.pal))
        self.top=r.add(crown(r.pal))
        self.work=True
        r.globals.update(sun=unit(v(-.76,.483,.43)),exposure=1.08)
        r.sky()
        self.arc=Climb()
    def animate(self,t):
        r=self.r
        if self.work:
            r.matrixlight(0,(0,0,2224.),965.,3700.)
            r.matrixlight(1,(0,0,1136.),2460.,4100.)
            self.work=False
        r.globals['exposure']=.91-.36*smooth(13.,16.,t)-.11*smooth(18.4,21.2,t)
        return self.arc.at(t)
class Climb:
    def __init__(self):
        path=np.array([
         # time / distance / bearing / height / target radius / aim height / azimuth offset / fov / bank
         [8.,3615.,-98.,281.,578.,568.,-6.,64.,-4.],
         [9.5,2296.,-82.,569.,532.,970.,-3.,73.,-7.],
         [11.,1594.,-59.,1153.,651.,1527., 9.,81.,-17.],
         [12.6,1160.,-34.,1799.,574.,2071.,22.,81.,-19.],
         [14.1,1290.,-7.,2615.,361.,2378.,11.,73.,-12.],
         [15.5,1781.,19.,3382.,56.,2307.,4.,63.,-7.],
         [17.5,1754.,53.,4355.,-48.,2233.,1.,57.,-4.],
         [19.5,1454.,78.,5403.,-97.,2281.,2.,59.,2.],
         [21.,1050.,101.,6940.,-121.,2250.,0.,59.,5.],
         [22.6,100.,121.,9100.,-120.,2400.,0.,55.,6.],
         [23.6,0.,127.,13400.,-120.,2450.,0.,64.,7.]])
        self.track=PchipInterpolator(path[:,0],path[:,1:],axis=0)
        self.bearing=CubicSpline(path[:,0],np.deg2rad(path[:,2]))
    def at(self,t):
        radius,deg,z,ta,tz,off,fov,roll=self.track(t)
        ang=self.bearing(t)
        eye=polar(radius,ang,z)
        look=polar(ta,ang+math.radians(off),tz)
        return Lens(eye,look,fov,roll,near=2.3,far=75000.)
