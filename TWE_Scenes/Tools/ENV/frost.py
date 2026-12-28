"""ICE-03 | pressure locks, frozen test corridor and road furniture."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface import *
def gate():
    a=Asset('ICE-03','Environments','Lock')
    m=Mesh()
    m.box((0,0,-.354),(690,52,.7),'Runway')
    a.one('Road',m,tr((155,0,0)),collision='box')
    m=Mesh()
    # Approach piers, 2.4 m across, shoulder plates set back from the lane.
    m.chamfer((0,0,.492),(5.77,2.4,.984),.249,'Steel')
    m.chamfer((0,0,1.31),(5.422,2.31,.678),.274,'Lead')
    m.chamfer((0,0,5.92),(3.479,1.795,9.155),.193,'Graphite')
    for side in both():
        m.box((0,side*.919,6.066),(2.72,.097,8.716),'Storm')
        for j in range(7):
            m.box((0,side*.986,2.05+1.196*j),(2.942,.097,1.105),'Steel' if j%2 else 'Lead')
            m.box((0,side*1.058,1.692+1.196*j),(2.388,.067,.058),'Alloy')
        for sz in (-1.15,1.15):
            m.cyl((sz,side*1.074,6.134),.054,9.312,'RimeMetal')
            for z in range(2,11): m.cyl((sz,side*1.074,z),.116,.091,'Nickel',12)
        with m.at(rot(pi if side<0 else 0)):
            m.chamfer((1.765,0,6.183),(.558,1.953,9.311),.145,'IcePaint')
            m.chamfer((2.016,0,5.478),(.41,1.571,7.312),.134,'Steel')
            m.box((2.229,0,5.463),(.075,1.216,6.977),'Jet')
            for i in range(14):
                z=2.32+.477*i
                m.box((2.288,0,z),(.103,1.094,.422),'Mill',rot(-.116,'Y'))
                m.box((2.34,0,z+.117),(.063,.826,.027),'Ash')
                for s in both():
                    m.cyl((2.358,s*.444,z-.034),.025,.041,'Nickel',8,'X')
                    if i>3 and i<7:m.box((2.352,s*.303,z-.061),(.03,.384,.087),'Ochre',rot(-.48*s,'X'))
            for k in both():
                m.cyl((2.059,k*.821,5.918),.066,8.646,'Jet')
                for j in range(5):
                    m.box((2.148,k*.848,2.308+1.752*j),(.096,.053,.428),'Warm' if j>2 else 'Mill')
                m.box((2.615,k*.757,1.2),(.081,.252,.105),'Warm')
            m.chamfer((1.817,0,9.96),(1.264,2.216,1.548),.217,'Steel')
            vent(m,(2.434,0,9.942),1.676,1.064,8,'Alloy','Lead')
            for j in range(5):
                m.box((2.898,.392*(j-2),.48),(.058,.123,.448),'Oxide',rot(-.432,'X'))
        for j in (-1,1):
            m.cyl((1.415*side,j*.923,5.4),.137,9.039,'Lead',12)
    a.part('Pier',m,.019,1,collision='complex')
    # Lane centers -6.6 and +5.2. Three freestanding piers.
    for i,y in enumerate((-12.50,-.70,11.10)):
        a.instance('Pier',tr((62,y,0)),f'Pier_{i+1}')
    m=Mesh()
    m.chamfer((0,0,10.926),(5.121,27.3,1.442),.348,'Graphite')
    m.chamfer((0,0,11.737),(5.662,27.623,.255),.431,'IcePaint')
    m.chamfer((0,0,11.941),(5.751,27.661,.192),.497,'Snow')
    for s in both():
        for y in (-5.9,5.9):
            with m.at(tr((2.53*s,y,10.851))@rot(0 if s==1 else pi)):
                m.box((0,0,0),(.281,9.465,.901),'Steel')
                m.box((.186,0,.03),(.174,9.134,.757),'Jet')
                for j in range(26): m.box((.29,-4.155+j*.331,.021),(.058,.213,.654),'Lead',rot(-.312,'X'))
                m.chamfer((.781,0,.606),(.718,3.421,1.717),.135,'Graphite')
                m.box((1.172,0,.611),(.112,3.245,1.568),'Mill')
                atlas(m,5 if y>0 else 4,(1.231,0,.611),(0,3.087,0),(0,0,1.46))
                for sign in both():
                    m.box((.526,3.28*sign,0),(.414,1.189,.903),'Tar')
                    if y<0:
                        for direction in both():
                            m.box((.749,3.28*sign+direction*.167,-.02),(.059,.474,.082),'Green',rot(.696*direction,'X'))
                    else:
                        for direction in both():m.box((.749,3.28*sign,-.014),(.059,.816,.094),'Marker',rot(.772*direction,'X'))
                    m.box((-.632,2.64*sign,-.646),(.214,1.751,.111),'Day')
        m.box((s*1.822,0,12.488),(.114,27.021,.078),'Steel')
        m.box((s*1.822,0,12.991),(.108,27.021,.084),'Nickel')
        for j in range(19):m.box((s*1.822,(j-9)*1.489,12.501),(.082,.078,1.01),'Graphite')
    for y in (-11.8,0,11.8):
        m.chamfer((0,y,12.683),(2.437,1.49,1.384),.165,'IcePaint')
        for s in both():vent(m,(1.236*s,y,12.67),1.266,.976,6,facing=rot(0 if s>0 else pi))
        m.cyl((0,y,14.942),.071,3.361,'Nickel')
        m.cyl((0,y,16.617),.125,.195,'Marker',12)
        for s in both():
            m.rod((0,y+s*.617,13.351),(0,y,15.268),.042,'Steel')
    a.one('Lintel',m,tr((62,-.7,0)),.013,1,collision='complex')
    m=Mesh()
    m.chamfer((0,0,5.085),(1.432,9.428,10.17),.124,'Graphite')
    for i in range(10):
        z=.558+i*.997
        m.box((-.756,0,z),(.15,9.262,.933),'Mill' if i%4 else 'BlueIron')
        m.box((-.84,0,z-.33),(.15,8.973,.106),'Lead')
        for j in (-1,1): m.box((-.869,3.999*j,z),(.152,.885,.891),'Lead' if i%2 else 'Jet')
        for s in both():
            for yy in (2.78,4.23):
                m.chamfer((-.975,s*yy,z),(.196,.211,.823),.034,'Graphite')
                for dz in (-.256,.245):
                    m.cyl((-1.094,s*yy,z+dz),.043,.064,'Nickel',8,'X')
            m.cyl((-1.129,3.637*s,z-.481),.113,.931,'RimeMetal',16,'Y')
            for t in both():m.cyl((-1.129,3.637*s+.341*t,z-.481),.135,.187,'Lead',16,'Y')
            m.box((-.872,1.945*s,z),(.137,1.307,.317),'BlueIron')
            if i in (4,5):
                m.box((-1.18,3.477*s,z),(.291,.541,.819),'Tar')
                m.cyl((-1.332,3.477*s,z),.193,.159,'Burnish',24,'X')
                m.cyl((-1.434,3.477*s,z),.155,.087,'Marker',24,'X')
    for s in both():
        m.box((-1.112,3.614*s,1.326),(.416,1.426,.456),'Oxide')
        m.box((-1.112,3.614*s,8.694),(.416,1.426,.456),'Oxide')
        m.box((.741,2.83*s,5.15),(.177,.233,9.99),'Steel')
    m.box((-1.185,0,5.055),(.361,2.991,1.581),'Jet')
    atlas(m,17,(-1.373,0,5.055),(0,-2.93,0),(0,0,1.401))
    a.one('Closed',m,tr((62,5.2,0)),.009,1,collision='box')
    m=Mesh()
    m.chamfer((0,0,.205),(7.953,.878,.419),.108,'Alloy')
    m.box((0,0,.564),(7.875,.424,.429),'Steel')
    m.box((0,0,.833),(7.944,.476,.158),'Polar')
    for s in both():
        for j in range(6):
            m.box((-3.21+1.26*j,s*.22,.58),(.731,.026,.085),'Mill' if j%3 else 'Ochre')
        m.box((s*3.691,0,1.17),(.081,.102,.334),'Lead')
        m.box((s*3.691,0,1.327),(.083,.095,.126),'Ash')
    a.part('Curb',m,.023,1,collision='box')
    rng=random.Random(59)
    for j,y in enumerate((-15.,14.)):
        for i in range(29):
            a.instance('Curb',tf((8*i-42,y+rng.uniform(-.45,.52),rng.uniform(-.717,-.32)),rx=rng.uniform(-.18,.19),ry=rng.uniform(-.05,.05),rz=rng.uniform(-.055,.075)),f'Baffle_{j}_{i:02d}')
    m=Mesh()
    for z,c,d in ((.164,'Graphite',.328),(.62,'Oxide',.586),(1.094,'Jet',.369),(1.473,'Alloy',.387),(1.818,'Ash',.302),(2.064,'Graphite',.195)):
        m.cyl((0,0,z),.112 if z>.3 else .285,d,c,10)
    m.cyl((0,0,2.756),.027,1.205,'Nickel',10)
    m.cyl((0,0,3.33),.066,.078,'Honey',8)
    a.part('Bollard',m,.005)
    for s in both():
        for j in range(8):
            a.instance('Bollard',tf((-25+24*j+2*s,12.639*s,rng.uniform(-.54,.12)),rx=rng.uniform(-.113,.139),ry=rng.uniform(-.088,.029)),f'Pole_{"L" if s>0 else "R"}_{j}')
    # Low-profile inset guide lights and abraded turn bars. Clear width = 9.4 m.
    m=Mesh()
    for j in range(48):
        t=max(0,min(1,(j-11)/14)); offset=-6.6*t*t*(3-2*t)
        for s in both():
            y=offset+s*4.29
            if j%2 and rng.random()>.51:
                m.box((j*3-28,y,.002),(rng.uniform(.403,1.091),.107,.005),'Ash')
            if j%4==0:
                m.box((j*3-27.026,y,.013),(.28,.121,.054),'Steel')
                m.box((j*3-27.113,y,.044),(.101,.093,.023),'Warm')
    for j in range(2):
        for sign in both():
            m.box((31+j*3+sign*.744,-3.921-.892*j,.012),(.12,1.12,.011),'Ash',rot(.748*sign))
    a.one('Guides',m)
    from service import equipment
    equipment(a)
    from floodlights import mobile
    mobile(a)
    a.finish(((62,-.7,6.7),37))
if __name__=='__main__':
    palette('Runway','b1bfcd',0,.58,shader='PackIce',maps={'Field':'T_ICE_Field.png'})
    gate();save_palette()
