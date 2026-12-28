"""Ground Logistics 07. A sealed nitrogen-jacketed case and its powered spreader.
Nominal deck is 1.60 x 1.74 m, 1.26 m high. The operator-facing side is -X.
"""
import sys,random,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from shop import *
def label(t,y,z,w,h,m='White',x=-.789):
    text(t,y,z,h,w,m,x)
def bar(p,q,w,k='White'):
    y,z=p;v,b=q
    steel((-.795,(y+v)*.5,(z+b)*.5),(.0019,math.hypot(y-v,z-b),w),k,0.,-math.atan2(b-z,v-y))
def fastener(x,y,z,r=.007):
    tube((x,y,z),r*1.39,.0041,'Tar','X',12,.0007)
    tube((x-.0037,y,z),r,.006,'Nickel','X',6,.00048)
def bowhandle(y):
    for z in (.95,1.25):
        tube((-.865,y,z),.0180,.151,'Steel','X',24)
        tube((-.804,y,z),.021,.041,'Graphite','X',24)
        tube((-.817,y,z),.022,.005,'Nickel','X',24)
        tube((-.933,y,z),.0215,.032,'Ochre','X',24)
        steel((-.788,y,z),(.019,.092,.055),'Jet',.008)
        for s in [-1.,1.]:fastener(-.8,y+.031*s,z,.0041)
    tube((-.94,y,1.1),.0196,.3,'Rubber','Z',64,.0006)
    for z in [.953,.978,1.225,1.246]:
        tube((-.94,y,z),.0202 if z==1.225 else .0217,.014,'Steel','Z',32)
    for z in [.967,1.236]:tube((-.94,y,z),.0218,.0048,'Ochre','Z',36)
def clasp(y,z,scale=1.):
    steel((-.754,y,z),(.051,.121*scale,.174*scale),'Tar',.011)
    steel((-.779,y,z+.006),(.032,.091*scale,.153*scale),'Steel',.013)
    steel((-.796,y,z+.005),(.026,.074*scale,.115*scale),'Jet',.009)
    steel((-.808,y,z+.011),(.017,.059*scale,.088*scale),'Nickel',.008)
    steel((-.816,y,z-.01),(.006,.033*scale,.019*scale),'Rescue',.002)
    for d in [-.05,.045]:tube((-.815,y,z+d),.007,.082*scale,'Graphite','Y',12)
    fastener(-.791,y,z+.071*scale,.0048)
def caddy():
    # Pallet skids with open slots. Alternating powder coat and bare inserts along the compression bands.
    steel((0.,0.,.654),(1.48,1.61,1.13),'CabinLead',.061)
    for j in [-1.,1.]:
        y=.612*j
        steel((0.,y,.072),(1.582,.167,.141),'Graphite',.029)
        steel((0.,y,.036),(1.568,.134,.054),'Steel',.011)
        steel((0.,y,.013),(1.493,.114,.025),'Tar',.006)
        for sx in [-1.,1.]:
            x=.754*sx
            for z in [.186,1.174]:
                steel((x,.793*j,z),(.101,.147,.183),'BeltSteel',.026)
                steel((x,.823*j,z),(.109,.096,.091),'Ochre',.017)
        steel((.008,.822*j,.654),(1.502,.082,.812),'ColdIron',.042)
        for index in range(7):
            x=(index-3)*.199
            steel((x,.853*j,.682),(.118,.032,.719),'CabinLead',.018)
        steel((-.751,.779*j,.634),(.086,.084,.884),'Nickel',.013)
        for y2 in [.072,.121,.659]:
            yy=y2*j
            steel((-.752,yy,.577),(.056,.044,.754),'BeltSteel',.014)
        for z in [.126,.214,.649,1.026,1.181]:
            fastener(-.794,.78*j,z,.0082)
    for z,h in [(.154,.095),(.994,.111),(1.115,.084),(1.187,.11)]:
        steel((.0,.0,z),(1.528,1.689,h),'Steel' if z>.2 else'Graphite',.021)
    steel((.0,.0,1.044),(1.55,1.697,.032),'Tar',.008)
    steel((.0,.0,1.068),(1.565,1.693,.009),'Nickel',.002)
    for i in [-1,1]:
        steel((.0,.456*i,1.232),(1.363,.431,.046),'CabinLead',.014)
        for k in range(6):
            steel(((k-2.5)*.229,.456*i,1.255),(.188,.346,.022),'Graphite',.01)
        for z in [.317,.624]:
            steel((-.749,.395*i,z),(.047,.401,.26),'Graphite',.024)
            steel((-.769,.395*i,z),(.032,.354,.218),'ColdIron',.018)
        # Closures at the outside corners; leave the centre clear of any protrusion.
        clasp(.593*i,1.068,.94)
        bowhandle(.258*i)
        for j in range(2):
            x=.487*i
            steel((x,.835*(2*(j%2)-1),.68),(.062,.052,.956),'Strap',.009)
        for y in [.642*i,.394*i]:
            steel((-.78,y,1.186),(.029,.06,.018),'Marker',.005)
    # A replaceable manifest and a latched thermal isolation panel on the upper belt.
    steel((-.776,0.,1.122),(.027,.344,.223),'Jet',.018)
    steel((-.79,0.,1.122),(.005,.316,.202),'Graphite',.002)
    label('基 站 补 给',-.016,1.167,.226,.033,'FrostWhite',-.795)
    label('COLD CHAIN    /    07',-.003,1.111,.242,.024,'IceLine',-.795)
    label('FS-04    00  172  145',-.013,1.068,.22,.015,'White',-.795)
    for j in [-1,1]:
        for s in [-1,1]:fastener(-.794,j*.143,1.12+s*.086,.0038)
    for i in range(2):
        z=.818-i*.217
        steel((-.768,-.383,z),(.038,.373,.201),'Jet',.013)
        steel((-.788,-.383,z),(.006,.345,.179),'White'if i else'OldYellow',.002)
    label('07',-.461,.827,.131,.103,'Jet',-.796)
    label('HE  /  021',-.299,.843,.122,.027,'Jet',-.796)
    label('小心轻放',-.297,.796,.108,.018,'Jet',-.796)
    label('S07   231 - 1702    /    4',-.378,.554,.263,.016,'Jet',-.796)
    track=-.521;rng=random.Random(9953)
    while track<-.245:
        w=rng.choice((1.,2.,3.,4.))*.00104
        steel((-.793,track,.622),(.0018,w,.071),'Tar',0.);track+=w+rng.choice((1.,2.75,.853))*.0014
    steel((-.763,.345,.826),(.038,.429,.183),'Lead',.017)
    for i in range(2):
        y=.25+i*.152
        bar((y,.763),(y,.875),.012);bar((y,.875),(y+.035,.843),.012);bar((y,.875),(y-.035,.843),.012)
    bar((.171,.753),(.484,.753),.008)
    for k in range(5):steel((-.795,.55-.029*k,.566),(.01,.019,.039),'BlueHot'if k<3 else'Graphite',.002)
    # Two load paths over the cap. Points at the four corners are pickup hardpoints.
    for y in [-.506,.506]:
        steel((.0,y,1.261),(1.437,.076,.009),'Strap',.002)
        for x in [-.591,.591]:
            steel((x,y,1.268),(.113,.119,.028),'Jet',.004)
            tube((x,y,1.293),.037,.055,'Steel','Z',24)
            tube((x,y,1.319),.041,.01,'Nickel','Z',24)
    return finish('Lander')
def hoist():
    for x in [-.591,.591]:
        steel((x,.0,1.564),(.155,1.296,.166),'Graphite',.029)
        steel((x,.0,1.615),(.17,1.264,.058),'Ochre',.014)
        for y in [-.506,.506]:
            tube((x,y,1.402),.069,.17,'Steel','Z',24)
            for z in (1.336,1.368,1.465):
                tube((x,y,z),.076,.012,'Tar','Z',24)
            tube((x,y,1.759),.077,.321,'Nickel','Z',24)
            tube((x,y,1.88),.119,.141,'Rubber','Z',24)
            tube((x,y,3.16),.054,2.64,'Steel','Z',24)
            tube((x,y,2.145),.067,.405,'FlightMetal','Z',20)
            for n in range(4):
                tube((x,y,2.165+n*.04),.069,.021,'Graphite' if n%2 else'Ochre','Z',20)
    for y in [-.136,.136]:
        steel((0.,y,1.728),(1.532,.163,.165),'Steel',.019)
        for i in range(9):
            tube((-.62+.155*i,y,1.807),.027,.029,'Nickel','Z',6)
    for side in [-1.,1.]:
        y=side*.574
        trace([(-.58,y,1.582),(-.28,y,1.472),(.34,y,1.48),(.571,y,1.606)],.021,'Rubber',True)
    return finish('Spreader')
a=caddy();c=hoist()
seal('GroundLogistics')

