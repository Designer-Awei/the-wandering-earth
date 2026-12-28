"""Mechanical detail down to the maintenance scale on camera-facing stacks."""
from cast import *
def cage(pal):
    k=Kit(pal);rng=np.random.default_rng(2625);U=rng.uniform;pick=rng.choice
    # Water injection, expansion joints and outriggers on the service side.
    for arm in range(-6,2):
        a=arm*tau/18;m=rz(a)
        def pt(x,y,z):return m@v(x,y,z)
        def block(x,y,z,w,d,h,col):k.box(pt(x,y,z),(w,d,h),col,m)
        def truss(a,b,w,col):k.beam(pt(*a),pt(*b),w,col)
        def tube(a,b,w,col):k.tube(pt(*a),pt(*b),w,col,seg=9)
        for sign in (-1.,1.):
            for gap,offset,dia,col in [(122,81,4.9,'Black'),(137,65,5.72,'Steel'),(148,56,2.2,'Brass'),(50,84,1.95,'Bone'),(82,87,3.22,'Black')]:
                tube((1540+offset,gap*sign,178.),(656+offset,gap*sign,1781.),dia,col)
            for n in range(25):
                z=184.+n*65.79
                x=1630.-(z-10.)*.55
                y=sign*132.
                block(x+76,y,z,43.,52.,5.,'ColdSteel')
                block(x+94,y,z+2.8,4.,46.,1.6,'Steel')
                block(x+80,y,z+2.8,19.,33.,2.,'Black')
                truss((x+69,y+sign*18,z+24),(x+91,y,z),3.5,'Steel')
                if n%3==0:
                    block(x+96,y,z+8.7,2.,46.,1.,'Orange')
                    for b in [-21.,-13.,-2.,6.,14.,21.]:
                        block(x+96,y+b,z+6.,.83,.77,8.,'Steel')
                    block(x+97,y+12,z-2.,2.,7.,1.3,'Amber')
                if n%5==0:
                    tube((x+33,y,z),(x+105,y,z),5.3,'ColdSteel')
                    block(x+115,y,z,9.,19.,18.,'Black')
                    for i in range(6):block(x+120,y,z+i*2.8-8.,2.,18.,.93,'Steel')
            for j in range(13):
                z=670.+76.*j
                x=1630.-(z-10.)*.55
                block(x+31,sign*17.,z,39.,26.,44.,'ColdSteel')
                block(x+52,sign*13.,z,6.,15.,33.,'Black')
                block(x+55,sign*13.,z,2.,9.,28.,'Steel' if j%3!=0 else 'Orange')
                if j%2==1:block(x+56,sign*13.,z-14.,2.,6.,1.8,'Silk')
            for j in range(4):
                p=sign*(42.+j*9.)
                tube((861.,p,1784.),(861.,p,1926.),3.5,'Brass' if j==0 else 'ColdSteel')
                for z in (1784.,1928.):tube((801.,p,z),(861.,p,z),3.5,'Steel')
            for y0 in [32.,74.]:
                k.cyl(pt(799.,y0*sign,1834.),17.,93.,'ColdSteel',seg=21)
                for z0 in (1787.,1817.,1851.,1881.):
                    k.cyl(pt(799.,y0*sign,z0),18.1,4.,'Steel',seg=21)
            # The outboard ladder and walkways cast a second set of shadows.
            for y in (19.,24.):
                block(836.,sign*y,1855.,1.22,1.22,149.,'Steel')
            for i in range(57):block(836.,21.5*sign,1784.+i*2.56,.695,6.8,.44,'ColdSteel')
            for level in range(5):
                height=1793.+27.*level
                block(833.,sign*56.,height,63.,75.,2.,'Steel')
                block(848.,sign*31.,height+5.,10.,24.,7.,'Black')
                block(848.,sign*51.,height+4.,27.,14.,1.,'Steel')
                for q in range(9):block(864.,sign*(21+q*8.7),height+2.,.64,.77,6.,'ColdSteel')
                block(864.,sign*56.,height+5.,.74,71.,.71,'Bone')
                if level%2==1:block(865.,sign*56.,height+3.2,1.,11.,1.2,'Silk')
        block(715.,0.,1792.,244.,186.,11.,'ColdSteel')
        block(789.,0.,1783.,86.,177.,7.,'Black')
        for j in range(20):
            y=(j-9.5)*8.6
            block(748.,y,1779.,172.,1.4,7.,'Steel')
            block(792.,y,1773.,49.,2.1,6.,'ColdSteel')
            if j%3==0:
                block(799.,y,1770.,24.,2.,1.44,'Amber')
        for z in (1891.,2027.,2121.):
            radius=798. if z<2000. else 756.
            for radius1 in (radius-16.,radius+16.):
                left=v(radius1*cos(pi/18),-radius1*sin(pi/18),z)
                right=v(radius1*cos(pi/18),radius1*sin(pi/18),z)
                for high in (0.,16.):k.beam(m@(left+v(0,0,high)),m@(right+v(0,0,high)),3.3,'ColdSteel')
                for j in range(23):
                    p=mix(left,right,j/23);q=mix(left,right,(j+1)/23)
                    k.beam(m@p,m@(q+v(0,0,16.)),1.32,'Steel')
                    k.beam(m@(p+v(0,0,16.)),m@q,1.32,'ColdSteel')
                    if j%5==0:k.box(m@(q+v(0,0,17.)),(3.,6.,2.),'Sodium' if j%2==0 else 'Warning',m)
            block(radius-15.,0.,z+17.,41.,2*radius*sin(pi/18),1.5,'Steel')
        # Sway cables fixed to the turbine crown
        for sign in (-1,1):
            for i in range(6):
                def point(u):
                    return pt(858+22*i+164*(1.-u)-157.*sin(pi*u),sign*(115+5*i-128*u),1296.+u*630.-53.*sin(pi*u))
                for j in range(15):
                    k.beam(point(j/15),point((j+1)/15),.86+i*.193,'Black')
                truss((855.,sign*(115.+5.*i),1296.),(1035.+i*22,sign*(115.+5.*i),1296.),3.77,'ColdSteel')
                truss((932.,sign*(115.+5.*i),1175.),(1023.+i*22,sign*(115.+5.*i),1296.),2.46,'Steel')
                truss((811.,sign*(-13.+5.*i),1926.),(976.,sign*(-13.+5.*i),1926.),4.,'ColdSteel')
                truss((813.,sign*(-13.+5.*i),1835.),(863.+i*22,sign*(-13.+5.*i),1926.),1.76,'Steel')
            block(976.,sign*12.,1929.,3.7,4.,2.85,'Warning')
            block(1143.,sign*134.,1299.,2.3,6.,1.84,'Sodium')
        # Cooling louvers between the ribs
        for dx in np.linspace(.16,.84,6):
            m2=rz(a+dx*tau/18)
            for z in [982,1225,1519,1746]:
                p=927.-z*.171
                k.box(m2@v(p+51.,0,z+31.),(7.,34.,47.),'Black',m2)
                for i in range(8):
                    k.box(m2@v(p+58.,0,z+8.+i*6.32),(11.,34.,2.),'Steel',m2@ry(.23))
                for x in (-17.,17.):k.box(m2@v(p+59.,x,z+31.),(8.,3.,55.),'ColdSteel',m2)
    return k.get()
def metering(pal):
    k=Kit(pal);rng=np.random.default_rng(25125)
    # Nested slotted thermal shield in front of the first expansion stage.
    for j in range(54):
        a=tau*j/54
        m=rz(a);s=.65+.31*sin(9.*a+.91)
        def p(x,y,z):return m@v(x,y,z)
        def part(x,y,z,w,d,h,c,r=None):k.box(p(x,y,z),(w,d,h),c,m if r is None else m@r)
        part(143.,0.,2322.,102.,13.,23.,'ColdSteel',ry(.244))
        part(116.,0.,2342.,68.,10.,9.,'Black',ry(.244))
        part(122.,-2.,2346.,36.,3.81,2.,'Sodium' if j%3 else 'Hot',ry(.244))
        part(175.,0.,2320.,5.,14.,50.*s,'Steel')
        k.tube(p(116.,-2.,2359.),p(187.,-3.,2328.),1.79,'Brass',seg=10)
        k.tube(p(173.,0.,2337.),p(226.,0.,2286.),2.56,'Steel',seg=10)
        part(186.,0.,2341.,6.,6.,1.,'Amber' if j%6==2 else 'Black')
        if j%3==1:
            for y in [-8.,8.]:
                k.tube(p(457.,y,2285.),p(548.,y,2316.),4.6,'ColdSteel',seg=12)
                k.tube(p(548.,y,2316.),p(633.,y,2316.),4.6,'Steel',seg=12)
                part(560.,y,2323.,28.,4.,4.,'Hot')
            part(488.,0.,2283.,44.,34.,49.,'Black')
            part(469.,0.,2305.,4.,31.,29.,'Steel')
            part(489.,0.,2310.,31.,22.,6.,'Sodium')
    k.cyl((0.,0.,2328.),92.,37.,'Black',seg=128,inner=.79)
    k.cyl((0.,0.,2345.),92.,6.,'Hot',seg=128,inner=.844)
    k.cyl((0.,0.,2346.),65.,9.,'Hot',seg=96)
    return k.get()
