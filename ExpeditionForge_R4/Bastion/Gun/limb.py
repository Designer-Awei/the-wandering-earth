"""Receding carriage. The accelerator forks share one centreline and aperture."""
from geo import *
def nose(m):
    m.mark('Blackened bore and folded induction throat')
    m.ringx(852.,1209.,[(0.,36.),(0.,64.),(.14,71.),(.29,71.),(.43,57.),(.71,55.),(.97,55.),(1.,53.),(1.,48.),(.70,43.),(.49,43.),(.41,38.)],'iron',48,.46)
    # A real recessed annulus, with dark return and field-limiting lamellae.
    m.cyl((916.,0.,0.),'x',38.,3.,'void',40)
    m.band((928.,0.,0.),'x',24.,37.,9.,'carbon',24,1.)
    m.band((932.,0.,0.),'x',20.,26.,6.,'titan',24,.6)
    for x in (959.,996.,1031.,1074.,1114.,1153.,1196.):
        ri=33.5+(x-959.)*.046
        m.band((x,0.,0.),'x',ri,ri+5.1,6.1,'shade' if x>1060 else 'bronze',40,.62)
    for a in range(0,360,30):
        # The crown is slotted. Alternating reveal widths leave breaks in reflected light.
        m.ribarc(1158.,1209.,a,4.6,43.,48.,'titan',2,.4)
    m.mark('Refractory collar with opposed exhaust gaps')
    m.ringx(894.,980.,[(0.,64.),(0.,75.),(.12,77.),(.27,77.),(.43,86.),(.72,86.),(1.,79.),(1.,60.),(.5,57.)],'cast',32,1.22,.5)
    m.ringx(917.,938.,[(0.,68.),(0.,82.),(.13,85.),(.9,85.),(1.,81.),(1.,68.)],'bone',32,.4,.5)
    m.ringx(953.,975.,[(0.,69.),(0.,89.),(.77,89.),(1.,86.),(1.,68.)],'iron',32,.67,.5)
    m.ringx(974.,1002.,[(0.,58.),(0.,89.),(.44,98.),(.87,98.),(1.,95.),(1.,55.)],'steel',24,.86,.5)
    m.ringx(1053.,1085.,[(0.,53.),(0.,96.),(.12,99.),(.45,99.),(1.,91.),(1.,54.)],'titan',24,1.3,.5)
    m.ringx(1133.,1210.,[(0.,53.),(0.,94.),(.17,96.),(.57,97.),(.86,90.),(1.,80.),(1.,53.)],'cast',24,1.3,.5)
    m.ringx(1190.,1220.,[(0.,46.),(0.,77.),(.34,81.),(.86,81.),(1.,76.),(1.,47.),(.87,44.),(.14,44.)],'titan',40,.61)
    m.band((1218.,0.,0.),'x',51.,54.,4.,'zinc',48,.56)
    m.band((1215.,0.,0.),'x',66.,71.,10.,'iron',48,.42)
    m.circle((1218.76,0.,0.),'x',60.5,18,2.86,cost=2)
    # Air gaps are open on port and starboard. Raised armour staves bridge the ribs.
    for a in (48,72,96,120,144,228,252,276,300,324):
        m.ribarc(981.,1188.,a,11.0,84.,100.2 if a not in (96,276)else 104.,'iron' if a%48 else 'slate',4,1.6)
        angle=deg(a);o=V((0.,cos(angle),sin(angle)))
        for x in (995.,1063.,1161.):
            m.screw(V((x,0.,0.))+o*(104.1 if a in (96,276) else 100.1),o,3.21,cost=1)
        for x in (1027.,1114.):
            m.ribarc(x-16.,x+16.,a,7.8,99.2 if a not in (96,276)else 103.7,101.8 if a not in (96,276)else 106.,'carbon',2,.32)
    m.mark('Sacrificial lip and shroud inspection hatch')
    for a in (0,180):
        m.ribarc(1151.,1181.,a,28.9,91.,99.7,'lunar',5,1.)
        m.ribarc(1153.,1164.,a,28.4,98.,100.7,'orange',5,.5)
        m.ribarc(1062.,1077.,a,29.,95.,100.,'carbon',7,.48)
        m.ribarc(984.,993.,a,27.,96.,100.,'zinc',5,.4)
        for j in (-1,1):
            for x in (981.,1069.,1169.):
                ang=deg(a+j*23.);d=(0.,cos(ang),sin(ang))
                m.screw((x,100.*d[1],100.*d[2]),d,2.65,cost=1)
    for a in range(0,360,30):
        m.ribarc(873.,908.,a,11.7,62.,71.,'steel' if a%60 else 'coal',3,.68)
    m.band((890.,0.,0.),'x',69.,73.,6.,'bronze',48,.46)
def carriage(m):
    m.mark('Recoil trough and split jacket')
    m.loft([(-77.,0.,0.,98.,78.),(-39.,0.,0.,122.,108.),(206.,0.,0.,122.,108.),(243.,0.,0.,99.,93.),(449.,0.,0.,99.,93.)],'iron',2.15,.69)
    m.cyl((633.,0.,0.),'x',48.,542.,'carbon',32,1.37)
    m.cyl((662.,0.,0.),'x',44.5,451.,'steel',36,.78)
    for j,x in enumerate((254.,310.,366.,422.,478.,534.,590.,646.,702.,758.,814.)):
        m.band((x,0.,0.),'x',43.,55.,23.,'cast'if j%2 else'iron',24,1.49)
        for h0 in (-1.,1.):
            m.band((x+h0*9.,0.,0.),'x',52.,56.4,3.92,'zinc' if j%3 else'bronze',24,.31)
    # Ribbed ceramic spine with dual cable tracks, visible down the central sight gap.
    for x in (167.,266.,365.,464.,563.,662.,761.):
        m.oct((x,0.,57.),(94.,47.,14.),'navy',13.,1.19)
        m.oct((x,0.,64.),(78.,33.,4.),'iron',6.,.83)
        m.slots((x-27.,0.,66.9),(7.7,0.,0.),(3.,28.,2.3),8,'carbon',b=.21)
        for i in (-1,1):
            m.box((x,18.9*i,64.),(74.,3.7,3.4),'bone',.55)
    m.cyl((840.,0.,0.),'x',65.,52.,'steel',24,1.6)
    m.band((854.,0.,0.),'x',52.,69.,12.,'carbon',24,.67)
    for i in (-1,1):
        m.conduit((49.,38.*i,40.),(773.,38.*i,40.),4.16,'copper','iron',12)
        m.conduit((58.,48.*i,36.),(789.,48.*i,36.),3.52,'bronze','steel',10)
        m.loft([(-84.,74.*i,11.,66.,89.),(-46.,78.*i,15.,72.,107.),(298.,78.*i,15.,72.,107.),(597.,78.*i,15.,72.,107.),(760.,78.*i,15.,72.,107.),(835.,69.*i,11.,60.,97.),(914.,59.*i,6.,43.,70.)],'coal',1.21,.38)
        m.loft([(-61.,93.*i,-37.,29.,35.),(108.,93.*i,-45.,48.,42.),(625.,93.*i,-45.,48.,42.),(761.,93.*i,-45.,48.,42.),(887.,60.*i,-31.,31.,32.)],'steel',1.42)
        m.conduit((19.,109.*i,15.),(825.,109.*i,15.),7.6,'iron','zinc',14)
        # Individual expansion joints are under the five armour sections. A
        # single metre-spanning bevel here gave a 1:3800 corner aspect ratio.
        centers=(-1.,113.5,268.5,423.5,578.5,733.5,783.)
        for s in (-1,1):
            for a,b in zip(centers,centers[1:]):
                # End faces sit inside a sleeve. Keep a smooth shaft, without
                # generating two hidden rows of cap bevels at every joint.
                m.cyl(((a+b)*.5,74.*i+s*12.,70.),'x',7.83,b-a-.14,'steel' if s>0 else 'copper',14)
            for a in centers[1:-1]:
                m.cyl((a,74.*i+s*12.,70.),'x',8.37,5.2,'iron',14)
        for j,x in enumerate((36.,191.,346.,501.,656.,811.)):
            m.mark('Ceramic track '+str(j+1)+' '+('STBD' if i>0 else 'PORT'))
            y=84.*i
            # A run of replaceable wear plates framed by a continuous guide.
            if j<5:
                m.oct((x,y,73.),(148.,64.,29.),'cast',12.,1.9)
                m.oct((x,y,86.),(145.,61.,19.),'lunar' if j not in (1,4)else 'salt',10.,2.12)
                m.oct((x,y,96.),(125.,47.,4.),'slate' if j!=3 else 'navy',7.,.79)
                for s in (-1,1):
                    m.box((x,y+24.53*s,98.),(101.,3.32,2.),'iron',.52)
                    m.screw((x+60.*s,y+19.7,98.),'z',2.71)
                    m.screw((x+60.*s,y-19.7,98.),'z',2.71)
                if j in (0,3):
                    m.sticker((x,y,98.18),38.,19.,'rail','z')
                    for dx in (-38.,38.):m.box((x+dx,y,98.67),(14.,30.,1.9),'carbon',.46)
                else:
                    m.oct((x-16.,y,98.),(79.,30.,3.),'carbon',3.4,.41)
                    m.slots((x-46.,y,100.),(8.4,0.,0.),(4.8,26.,2.24),8,'iron',(0.,-22.,0.),.21)
                    m.oct((x+38.,y,99.),(22.,27.,3.6),'bone',6.,.69)
                m.box((x+61.,y,88.),(8.4,63.,17.),'orange' if j in (0,4)else 'navy',1.)
                m.box((x-50.,i*115.,34.),(36.,7.,56.),'slate',1.3)
                m.box((x-50.,i*119.,41.),(31.,2.4,8.),'honey' if j==4 else'iron',.37)
            else:
                m.loft([(735.,y,78.,62.,29.),(805.,y,78.,62.,29.),(867.,65.*i,59.,46.,35.),(919.,47.*i,41.,37.,26.)],'lunar',1.8)
                m.loft([(748.,y,93.,43.,6.),(799.,y,93.,43.,6.),(856.,65.*i,76.,35.,7.)],'cast',.77)
                m.slots((757.,y,96.7),(8.,0.,0.),(4.5,45.,1.9),5,'honey',(0.,0.,-18.*i),.19)
        # Inner rail caps form two leading lines towards the single muzzle.
        # Joints run below the removable rail clamps and are hidden by them.
        for h0,w,z,y,d,k,b in [(28.,774.,102.,9.4,10.,'navy',1.58),(25.5,769.,107.2,4.8,1.75,'zinc',.52)]:
            edges=[-h0]+[60.+104.*j for j in range(7)]+[w-h0]
            for x0,x1 in zip(edges,edges[1:]):
                m.box(((x0+x1)*.5,59.*i,z),(x1-x0-.16,y,d),k,b)
        for j in range(7):
            x=60.+104.*j
            m.box((x,52.*i,84.),(76.,6.8,16.),'carbon',1.21)
            m.box((x,48.5*i,87.),(56.,1.6,3.8),'bronze',.51)
            m.box((x,56.*i,103.),(11.,16.,14.),'iron',.91)
            m.box((x,56.*i,110.25),(3.,13.,1.5),'pearl' if j in(2,5)else 'honey',.43)
        # Pistons ride through the stationary polished collars.
        m.cyl((529.,160.*i,86.),'x',9.6,392.,'bright',22,.82)
        m.band((660.,160.*i,86.),'x',9.2,13.3,16.,'titan',16,.66)
        m.loft([(677.,131.*i,61.,33.,57.),(714.,139.*i,72.,74.,79.),(748.,139.*i,68.,74.,79.),(774.,119.*i,42.,37.,45.)],'navy',1.82)
        m.cyl((724.,172.*i,74.),'y',22.,21.,'iron',18,.84)
        m.cyl((724.,182.5*i,74.),'y',14.,5.,'zinc',12,.5)
        m.circle((724.,185.*i,74.),(0,i,0),10.,6,1.53,cost=0)
        for x in (283.,374.,465.,556.,647.,738.):
            m.box((x,73.*i,103.7),(66.,9.,6.8),'carbon',.93)
            m.slots((x-23.,73.*i,107.43),(15.,0.,0.),(13.,5.26,1.31),4,'BG_Charge',b=.39)
        m.ribarc(933.,939.,90.*i,21.,85.,87.,'BG_Charge',6,.4)
        m.prism((0.,122.*i,-8.),[(648.,-49.),(769.,-49.),(847.,-24.),(847.,25.),(778.,43.),(672.,29.)],12.,'lunar',1.52)
        m.sticker((745.,128.09*i,-14.),106.,53.,'heat',sign(i))
        for x in (524.,572.,620.):
            m.box((x,117.*i,-3.),(41.,8.,101.),'iron',1.38)
            m.slots((x,121.8*i,-31.),(0.,0.,8.1),(32.,3.,3.5),9,'slate',b=.24)
    m.mark('Tension links')
    for x in (97.,387.,623.,807.):
        y=82. if x<800 else 69.
        for s in (-1,1):m.span((x,y*s,-49.),(x,31.*s,-50.),19.,15.,'cast',1.1)
def slide():
    m=Part('BGSlide');carriage(m);nose(m)
    # Taper the two high rail covers below the cockpit sill over the complete
    # slide stroke. Transport the weighted normals by the inverse Jacobian.
    xyz=np.asarray(m.points);tri=np.asarray(m.tris);n=np.asarray(m.nos)
    x=xyz[:,0];z=xyz[:,2].copy()
    w=np.clip((x-71.)/138.,0.,1.)
    a=.455+.545*w*w*(3.-2.*w)
    slope=.545*6.*w*(1.-w)/138.
    above=np.maximum(0.,z-42.)
    xyz[:,2]+=above*(a-1.)
    n[:,:,2]/=np.where(z>42.,a,1.)[tri]
    n[:,:,0]-=n[:,:,2]*(above*slope)[tri]
    n/=np.maximum(1.e-8,np.linalg.norm(n,axis=2,keepdims=True))
    m.points=xyz;m.nos=n
    return m
