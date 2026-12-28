"""Long-range relief carrier. Authored UE centimetres, +X is the bow."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
B=D.parent
F=D/'Shipyard'
F.mkdir(exist_ok=True)
sys.path[:0]=[str(B),str(B/'Art')]
SHIP='RVDaybreak'
if __name__=='__main__' and 'bake' in sys.argv:
    import finish
    finish.G=finish.sb.D=finish.sb.C=F
    finish.process('SM_PS_'+SHIP)
    raise SystemExit
import hardkit as kit
from rv_forge import loft,drive
kit.G=kit.F=F
def keel(m):
    # The deep ventral keel floats below a long continuous flight gallery.
    loft(m,[(-9217,0,331,2221,1567),(-7834,0,468,2903,2329),(-5116,0,452,2712,2210),
            (-3179,0,417,2020,1632),(2130,0,336,2194,1431),(3978,0,265,2571,1571),
            (6831,0,312,1715,1290),(8867,0,375,1282,814)],'char',19)
    loft(m,[(-8475,0,-286,2290,1576),(-5293,0,-511,2181,1889),(-4413,0,-924,1635,1771),
            (-1916,0,-1023,1512,1557),(864,0,-982,1561,1481),(2783,0,-724,1644,1246),
            (6036,0,-441,1093,1019),(7841,0,-268,715,476)],'smoke',21)
    loft(m,[(-6876,0,957,2361,1824),(-4869,0,1124,2614,1494),(-3495,0,1494,1779,1266),
            (-694,0,1061,1243,891),(4961,0,764,914,715),(6590,0,744,727,358)],'slate',35)
    # Bridge bridge-deck, shielded observation ports, dual aerials and flight control blister.
    loft(m,[(-6640,0,1931,984,655),(-5770,0,2293,1061,1060),(-4281,0,2391,988,1091),(-3426,0,1743,583,631)],'char',20)
    m.box((-4927,0,2765),(1861,1791,288),'black',41)
    m.box((-4977,0,2921),(1947,1856,158),'shell',25)
    for k in range(4):
        x=-5351+k*251
        m.cyl((x,-144+181*k,3127),'z',53,718-66*k,'edge',9)
        m.cyl((x,-144+181*k,3508-33*k),'z',36,58,'redled',8)
    for i in range(7):
        x=-5472+i*1195
        m.box((x,0,-1671+abs(i-3)*89),(1124,1416,384),'steel' if i%2 else 'slate',22)
        m.box((x,0,-1862+abs(i-3)*89),(972,1232,92),'char',17)
    for s in [-1,1]:
        # Gallery and flanking plates enclose a sequence of launch bays.
        for j in range(9):
            m.box((-5721+188*j,s*906,2772),(123,44,88),'warmled' if j%5 else 'char')
        m.box((-398,s*1170,433),(8114,613,1054),'coal',23)
        m.span((-3710,s*1544,982),(3610,s*1544,889),223,141,'steel',13)
        m.span((-4180,s*1577,-69),(3671,s*1577,-179),228,239,'shell',24)
        for j in range(7):
            x=-3530+1044*j
            m.box((x,s*1500,339),(903,106,431),'black',21)
            m.box((x,s*1584,541),(836,107,78),'blueled' if j%3 else 'warmled')
            m.box((x,s*1517,137),(786,112,46),'steel')
            for i in range(3):
                m.box((x+i*170-142,s*1613,273),(68,103,54),'warmled' if (j+i)%4 else 'coal')
            m.span((x-332,s*1680,-76),(x-613,s*1572,966),178,102,'slate',15)
            m.box((x-141,s*1164,1001),(957,988,243),'shell' if j%3 else 'blue',35,t=(s*-12,0,0),s=1)
            m.box((x-123,s*921,-779),(857,542,1143),'shell' if j%4 else 'slate',39,t=(s*-13,0,0),s=1)
            m.box((x-39,s*1172,-1031),(669,81,263),'teal' if j in (2,3,4) else 'smoke',11)
        # Long dual launch rails. Strong enough on screen to read below 300 pixels.
        y=s*1193
        loft(m,[(3074,y,-42,1711,1941),(4712,y,135,1449,1716),(6319,y,261,992,1310),
                (9410,y,315,667,722),(10212,y,373,501,493)],'slate',29)
        loft(m,[(3838,y,753,1286,788),(5581,y,791,1286,611),(6914,y,764,1013,528),
                (9583,y,631,721,351)],'shell',18)
        for j in range(4):
            x=4791+1066*j
            m.box((x,s*(2037-j*106),246),(977,107,476-j*48),'teal' if j==1 else 'char',19)
            for i in range(3):m.box((x-321+i*132,s*(2102-j*106),168),(72,47,91),'warmled' if j!=1 else 'black')
        m.cyl((9798,y,369),'x',170,1976,'carbon',10)
        m.cyl((10794,y,369),'x',119,39,'blueled',10)
        # Side-hung reactor pods and heat sinks hang beneath a stepped aft cowl.
        y=s*2280
        m.span((-6441,s*1294,76),(-5634,y,-163),719,1452,'steel',32)
        loft(m,[(-9243,y,-202,1211,1411),(-8205,y,-171,1947,1951),(-5721,y,-167,1643,1747),
                (-4804,y,164,1258,1392),(-3748,y,288,876,746)],'char',30)
        for j in range(7):
            x=-8056+382*j
            m.box((x,s*3041,-329),(224,466,1423),'slate' if j%2 else 'steel',14,t=(0,-15,0),s=1)
            m.box((x,s*3253,-505),(106,152,653),'char')
        loft(m,[(-8362,y,608,1706,583),(-7777,y,801,2103,721),(-5119,y,782,1464,661),(-3731,y,529,693,273)],'shell',29)
        m.box((-6922,y,1113),(1427,1671,138),'teal',24)
        m.box((-8648,y,-941),(831,1366,351),'slate',17)
        m.prism((-7180,s*2361,-823),[(-953,125),(-1094,-1185),(-467,-1002),(524,142)],420,'steel',15,t=(s*27,0,0))
        drive(m,(-9671,y,-124),674,'blueled','steel',0)
        drive(m,(-9724,s*671,642),593,'blueled','smoke',0)
        drive(m,(-9640,s*556,-521),471,'blueled','smoke',0)
        for j in range(3):
            x=-6977+548*j
            m.box((x,s*1493,1386),(432,331,826),'slate',19)
            m.box((x,s*1671,1538),(243,44,59),'warmled')
        m.box((-4428,s*1967,476),(669,947,614),'slate',33)
        m.cyl((-4428,s*1967,864),'z',386,226,'char',12)
        m.cyl((-4301,s*1967,1093),'z',261,301,'shell',12)
        for i in (-1,1):m.cyl((-3632,s*1967+i*118,1133),'x',63,1436,'carbon',10)
    return m
if __name__=='__main__':
    if 'shape' in sys.argv:keel(kit.Model(SHIP)).commit()
    elif 'export' in sys.argv:
        kit.export(['SM_PS_'+SHIP])
        (F/'OrbitalRescue.blend').replace(F/'Daybreak.blend')
    else:raise ValueError(sys.argv)
