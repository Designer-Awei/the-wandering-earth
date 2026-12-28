"""ORB-02 • Original orbital research station. Airlock axis is +X. Units in metres."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from orbwork import *
def cage(a):
    m=Mesh()
    # Six metre lattice section. Unclad side exposes coolant and braided cable trunks.
    for i in range(4):
        with m.at(rot(pi*i*.5)):
            x=.733
            spar(m,(x,.733,0),(x,.733,6.),.081,'FrostWhite','Tungsten')
            for j in range(3):
                z=j*2.
                m.box((x,.733,z+.066),(.211,.226,.219),'Invar')
                m.cyl((x+.109,.733,z+.073),.068,.078,'Heatpipe',12,'X')
                m.cyl((x+.153,.733,z+.073),.034,.05,'Tungsten',6,'X')
                m.rod((x,-.733,z+.051),(x,.733,z+.051),.056,'FrostWhite',10)
                m.rod((x-.077,-.733,z+.189),(x-.077,.733,z+.189),.029,'Invar',8)
                for d in both():
                    spar(m,(x,d*.706,z+.089),(x,0,z+1.054),.043,'Flax' if j!=1 else 'FrostWhite')
                    m.rod((x,0,z+1.054),(x,d*.706,z+2.01),.045,'FrostWhite')
                    m.rod((x-.129,.711*d,z+.056),(-.342,.711*d,z+.571),.028,'Tungsten')
                m.box((x,0,z+1.051),(.142,.187,.163),'Invar')
                if (i+j)%3==0:
                    with m.at(tf((.894,0,z+.428))):pallet(m,ZERO,.36)
                    m.box((x,.536,z+.196),(.2,.066,.148),'Binder')
            for j in range(2):
                y=.419-j*.129
                spar(m,(.554,y,0),(.554,y,6.),.037 if j else .058,'Invar' if j else 'Heatpipe','Baffle')
                for k in range(14):m.cyl((.554,y,k*.444+.217),.043 if j else .072,.071,'Tungsten',10)
            if i>1:
                for j in range(3):
                    m.rod((.789,-.462,2*j+.251),(.892,-.462,2*j+.251),.023,'Tungsten')
                    m.rod((.789,-.462,2*j+1.764),(.892,-.462,2*j+1.764),.023,'Tungsten')
                    m.rod((.892,-.462,2*j+.251),(.892,-.462,2*j+1.764),.022,'Binder')
    for k in range(5):
        def point(t):
            ang=t*4.071+.096*k
            return (.391*cos(ang),.42*sin(ang),6.*t)
        segments(m,[point(i/28.) for i in range(29)],.028,'Tungsten' if k!=2 else 'Copper')
    m.cyl((0,0,3.),.243,6.014,'Tungsten',16)
    for j in range(9):
        m.cyl((0,0,.407+.657*j),.273,.044,'Heatpipe',16)
    a.part('Warren',m,collision='complex')
    # Full-size forward service uprights on dissimilar lines of sight.
    for p,phase,n,tag in [((6.19,3.15,-5.193),.073,3,'Arm'),((11.12,-7.65,-14.327),-.438,3,'Base'),((24.7,18.8,-15.193),.112,6,'Insulator')]:
        for i in range(n):
            a.instance('Warren',tf((p[0],p[1],p[2]+i*6.),rz=phase),f'{tag}_{i}')
    for j in range(4):
        a.instance('Warren',tf((2.+j*6,3.15,-4.392),ry=pi/2),f'Beam_{j:02d}')
    for j in range(5):
        a.instance('Warren',tf((24.7,3.113+j*6,-4.392),rx=-pi/2),f'BeamB_{j:02d}')
    # Hinges and umbilical running between the collar and upright.
    m=Mesh()
    for s in both():
        for j in range(3):
            z0=1.77+s*(1.413+.321*j)
            z1=1.77+s*(2.212+1.387*j)
            p=(.716,2.215-.194*j,z0);q=(6.11,2.932,z1)
            spar(m,p,q,.116 if j==0 else .081,'FrostWhite' if j!=2 else 'Tungsten')
            if j!=1:
                m.rod((1.441,1.865,z0),(5.663,2.671,1.77+s*3.663),.034,'Copper',10)
            for k in range(6):
                pos=V(p).lerp(V(q),.13+k*.148)
                m.cyl(pos,.139,.124,'Invar',12,'X')
        # Two groups of sagging insulation sleeves, fixed at both ends.
        for k in range(6):
            pts=[(1.016+4.636*i/35,1.877+.073*k+.731*i/35+.072*sin(i*.296+k*.377),1.77+s*(1.011+.447*sin(i*pi/35)+.031*k+.482*i/35)) for i in range(36)]
            segments(m,pts,.026 if k%2 else .044,'Baffle' if k!=2 else 'Flax','FrostWhite')
        # Folded helical antenna and docking mast on the outer rim.
        spar(m,(.996,2.109,.97+s*.97),(3.804,2.964,.97+s*.97),.073)
    for j in range(4):
        m.box((3.17,2.536,.587+j*.716),(.211,.736,.179),'Tungsten')
        m.cyl((3.17,2.181,.587+j*.716),.093,.064,'Heatpipe',16,'Y')
    m.chamfer((3.17,2.635,1.614),(1.194,.671,3.897),.174,'Tungsten')
    for i in range(3):
        cushion(m,(3.18,2.262,.341+1.263*i),(1.058,0,0),(0,0,1.243),.065,'Kapton' if i==2 else 'Beta',seed=i+12)
        for x in (2.59,3.711):
            m.cyl((x,2.179,.314+1.268*i),.026,1.238,'Heatpipe',10)
            for t in both():m.rod((x,2.146,.314+1.268*i+t*.527),(x,2.533,.314+1.268*i+t*.527),.031,'Invar')
    m.box((3.173,2.107,1.768),(.521,.066,.319),'Baffle')
    atlas(m,13,(3.173,2.065,1.766),(.484,0,0),(0,0,.239),'Stencil')
    # Pairs of struts provide a physical load path on the return side.
    for y in (-1.86,-2.386):
        spar(m,(.211,y,.096),(2.27,-5.25,-4.521),.141,'FrostWhite')
        spar(m,(1.311,y,-1.85),(11.03,-7.54,-5.159),.154,'Invar')
        spar(m,(2.27,-5.25,-4.521),(10.83,-7.58,-5.27),.136,'Tungsten')
        spar(m,(.22,y,.13),(10.66,-7.35,.069),.101,'FrostWhite')
        for j in range(6):
            p=(.216+(j+.17)*1.718,y-.869*j,.084)
            q=(p[0]+1.037,p[1]-.737,-2.061-.481*j)
            spar(m,p,q,.052,'Invar')
    a.one('Struts',m,collision='complex')
def module(a):
    # Pressure module with rigid barrel and subtly inflated individual blanket segments.
    m=Mesh()
    m.lathe([(1.592,-5.26),(2.338,-4.434),(2.416,-3.96),(2.416,3.96),(2.338,4.434),(1.592,5.26),(1.376,5.26),(1.376,-5.26)],'Tungsten',64)
    for i,ang in enumerate(angles(14)):
        with m.at(rot(ang)):
            for j in range(6):
                z=-3.287+j*1.315
                m.ring((0,0,z),2.361,2.451,1.276,'Invar',5,-.219,.219)
                if (j+2*i)%13!=3:
                    cushion(m,(2.47,0,z),(0,1.024,0),(0,0,1.276),.1,'Beta' if (i+3*j)%12 else 'Kapton',13,12,i+j*14)
                else:
                    pallet(m,(2.561,0,z),.44)
                if (i+j)%4==1:
                    m.box((2.65,0,z),(.077,.473,.257),'Tungsten')
                    atlas(m,15,(2.694,0,z),(0,.437,0),(0,0,.219),'Stencil')
                if i%3==0:
                    for y in (-.092,.051):
                        m.cyl((2.613,y,z),.043,1.361,'Heatpipe',12)
                        m.cyl((2.613,y,z-.513),.059,.247,'Invar',12)
            if i%3:
                for d in (-2.12,-.84,.573,1.963,3.237):
                    hardline(m,[(2.433,.521,d-.413),(2.638,.521,d-.383),(2.638,.521,d+.383),(2.433,.521,d+.411)],.026,'Binder','Invar')
            for sign in both():
                m.rod((2.49,0,sign*3.981),(1.744,0,sign*5.034),.079,'Invar',12)
                m.chamfer((2.431,0,sign*4.117),(.316,.436,.362),.043,'Tungsten')
                for k in (-1,1):m.box((2.597,k*.141,sign*4.117),(.064,.073,.247),'Heatpipe')
    for direction in both():
        for z,rr,h,c in [(3.92,2.581,.093,'Tungsten'),(4.116,2.43,.181,'Invar'),(4.269,2.401,.086,'Heatpipe'),(4.675,2.144,.37,'Invar'),(5.056,1.883,.552,'FrostWhite'),(5.321,1.934,.165,'Tungsten'),(5.634,1.63,.617,'Invar'),(5.941,1.876,.173,'Heatpipe')]:
            m.ring((0,0,z*direction),1.29,rr,h,c,64)
        m.cyl((0,0,direction*5.866),1.292,.134,'Tungsten',48)
        m.ring((0,0,direction*5.961),1.084,1.111,.072,'FrostWhite',64)
        bolts(m,(0,0,direction*6.053),1.713,48,.043,.066,'Invar')
        for i,ang in enumerate(angles(12)):
            with m.at(rot(ang)):
                m.box((1.63,0,direction*5.711),(.421,.171,.491),'Tungsten')
                m.box((1.884,0,direction*5.716),(.133,.091,.388),'Binder' if i%3==1 else 'Invar')
                if i%3==1:m.box((1.938,0,direction*5.812),(.141,.068,.178),'Cold')
    a.part('Dock',m,collision='complex')
    for i,mat in enumerate((tf((13.7,-10.441,-.028),rz=.154),tf((24.7,14.92,-1.609),rx=pi/2),tf((24.7,26.931,-1.609),rx=pi/2),tf((6.376,6.204,6.382),ry=pi/2),tf((-.193,6.204,6.382),ry=pi/2)@Matrix.Scale(.71,4))):
        a.instance('Dock',mat,f'Lab_{i:02d}')
    m=Mesh();m.cyl(ZERO,1.326,4.05,'Invar',40,'X')
    for k in range(7):
        m.cyl((-1.771+k*.59,0,0),1.439,.223,'FrostWhite',40,'X')
    a.part('Adapt',m,collision='complex')
    a.instance('Adapt',tf((12.026,-8.417,-.612),rz=-.68),'Regulator')
    a.instance('Adapt',tf((6.1,4.361,6.311),rz=pi/2),'RegulatorB')
def wings(a):
    m=Mesh()
    # Two articulated banks and a clear central service spine.
    with m.at(rot(pi/2,'Y')):
        for r,z,h,c in [(.592,.0,.426,'Tungsten'),(.617,.227,.063,'FrostWhite'),(.531,.461,.414,'Invar'),(.581,.678,.095,'Baffle'),(.542,.729,.051,'Heatpipe'),(.397,.916,.372,'Kapton')]:
            m.cyl((0,0,z),r,h,c,36)
        for angle in angles(12):
            with m.at(rot(angle)):
                m.box((.519,0,.471),(.072,.131,.342),'Heatpipe')
        bolts(m,(0,0,.278),.561,24,.029,.038,'Baffle')
    for s in both():
        for y in (.141,2.47):
            m.cyl((9.963,s*y,0),.059,18.116,'FrostWhite',12,'X')
            m.cyl((10.,s*(y+.032),-.132),.028,17.89,'Invar',8,'X')
        for j in range(8):
            x=2.27+j*2.219
            m.box((x,1.312*s,-.031),(2.161,2.281,.074),'Baffle')
            for d in both():
                # Dense panel microstructure and thin reflective bus ribbons.
                m.card((x,1.312*s,.021*d+.041*d),(2.154,0,0),(0,d*2.226,0),'Cells',(0,0,2,2))
                m.box((x,1.312*s+d*1.104,0),(2.152,.028,.119),'Copper')
                m.box((x+d*1.077,1.312*s,0),(.026,2.266,.119),'Invar')
            m.cyl((x+1.107,s*1.258,-.012),.029,2.442,'Heatpipe',8,'Y')
            for k in range(4):
                m.box((x-.978+k*.578,1.312*s,-.087),(.024,2.227,.087),'Tungsten')
            m.box((x,.153*s,-.076),(.521,.163,.166),'Invar')
            m.cyl((x,.156*s,-.174),.057,.059,'Binder',8)
        for t in range(11):
            x=1.017+t*1.712
            m.rod((x,.219*s,-.119),(x+1.682,2.413*s,-.119),.017,'Heatpipe',6)
            m.rod((x,2.413*s,-.119),(x+1.682,.219*s,-.119),.017,'Invar',6)
        m.rod((.704,0,0),(1.147,s*2.427,0),.073,'FrostWhite')
        m.cyl((19.,1.247*s,0),.064,2.511,'Invar',12,'Y')
    a.part('Wing',m,sockets={'Gimbal':[0,0,0]})
    mounts=[((13.7,-10.441,6.081),1.04,-.083,-.731),((13.7,-10.441,-6.131),1.313,.12,-.729),
            ((12.476,6.204,6.382),1.296,.113,.499),((24.7,32.991,-1.609),.26,-.471,1.247),((24.7,32.991,-1.609),.281,.372,1.691),
            ((6.19,3.15,-5.19),1.26,.027,.671)]
    for i,(p,rx,ry,rz) in enumerate(mounts):
        a.instance('Wing',tf(p,rx,ry,rz),f'PV_{i:02d}',movable=True)
    # Tracking dish on a gantry above the dock. Dark rib lines show against the light.
    m=Mesh()
    m.lathe([(.131,.0),(.459,.036),(.829,.143),(1.143,.24),(1.197,.279),(1.18,.321),(1.139,.289),(.816,.192),(.446,.111),(.128,.083)],'FrostWhite',48)
    m.cyl((0,0,-.22),.326,.602,'Tungsten',24)
    for i,ang in enumerate(angles(16)):
        with m.at(rot(ang)):
            m.rod((.249,0,-.132),(1.171,0,.243),.021,'Invar',8)
            if i%4:continue
            m.rod((1.099,0,.27),(.053,0,1.311),.019,'Invar',8)
    m.cyl((0,0,1.318),.102,.263,'Copper',12)
    m.cyl((0,0,1.16),.176,.141,'Baffle',16)
    m.torus((0,0,.307),1.206,.021,'Tungsten',64,8)
    a.part('Dish',m)
    for i,(p,ax,ay) in enumerate([((7.331,6.711,9.191),-.731,-.693),((5.131,6.711,9.191),-.371,-.641),
                ((12.084,-7.791,3.21),-.936,-.833),((24.661,18.33,20.933),.498,-.467)]):
        a.instance('Dish',tf(p,ax,ay),f'Comms_{i:02d}',movable=True)
    # Platform and anchorage, plus asymmetric white/red wing-end lamps.
    m=Mesh()
    for p,rx,ry,rz in mounts:
        m.cyl(p,.47,.721,'Tungsten',16)
        m.cyl((p[0],p[1],p[2]+.28),.621,.209,'Invar',24)
    for j in range(3):
        hardline(m,[(1.337,2.661,1.594+.091*j),(1.555,2.853,1.594+.091*j),(1.899,3.211,-3.856+.073*j),(2.301,3.211,-4.146+.073*j)],.043,'Tungsten' if j else 'Binder')
    spar(m,(-.023,1.851,3.25),(-.119,5.819,6.543),.164,'Invar')
    spar(m,(2.613,3.224,-4.593),(2.613,5.776,6.381),.211,'Tungsten')
    spar(m,(11.238,-7.597,-3.217),(11.336,-7.321,3.044),.178,'Invar')
    spar(m,(11.31,-7.61,-9.71),(11.884,3.137,-4.362),.094,'Invar')
    spar(m,(11.18,-7.843,-9.814),(6.188,3.295,-4.36),.122,'Tungsten')
    for p in ((6.11,3.211,12.969),(10.94,-7.611,3.909),(6.291,3.145,-5.433)):
        m.box(p,(1.534,1.563,.411),'Invar')
        for sign in both():
            m.cyl((p[0],p[1]+.661*sign,p[2]+.271),.082,.173,'Marker',12)
    a.one('Anchorage',m,collision='complex')
def station():
    a=Asset('ORB-02','Environments','Keel')
    cage(a);module(a);wings(a)
    from outer import assembly
    assembly(a)
    a.finish(((12.4,3.,.41),43.8))
if __name__=='__main__':
    station();save_palette()
