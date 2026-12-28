"""Service manifold for the freight spine. Local axis X along the raceway, local
origin at the pre-existing open tube ends. No visual changes to the team modules."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import *
def cover(rear=False):
    steel((.091,.049,0.),(.136,.782,1.193),'Graphite',.061)
    steel((.069,.074,0.),(.118,.684,1.114),'Lead',.033)
    for s in (-1.,1.):
        z=s*.32
        tube((.034,0.,z),.284,.149,'Tar','X',36,.0064)
        tube((-.035,0.,z),.271,.041,'Nickel','X',36,.006)
        tube((-.066,0.,z),.258,.028,'Steel','X',36,.005)
        tube((-.086,0.,z),.194,.025,'Jet','X',40,.005)
        tube((-.107,0.,z),.168,.033,'Graphite','X',40,.003)
        tube((-.123,0.,z),.135,.009,'Lead','X',36,.001)
        for j in range(10):
            t=2*pi*j/10.
            y=.225*cos(t);h=z+.225*sin(t)
            tube((-.087,y,h),.0207,.018,'Jet','X',12,.0016)
            tube((-.096,y,h),.014,.016,'Nickel','X',6,.0012)
            tube((-.106,y,h),.0072,.006,'Steel','X',6,.0005)
        for j in (-1,1):
            steel((-.13,.089*j,z),(.023,.022,.154),'Steel',.005)
            steel((-.141,.089*j,z),(.009,.016,.035),'Ochre',.003)
        text('A1'if s>0 else'A2',0.,z+.017,.042,.115,'White',-.132)
        text('FLOW',0.,z-.036,.013,.091,'Nickel',-.133)
        tube((.016,.32,.12*s),.109,.067,'Tar','X',24,.005)
        for j,(r,m)in enumerate([(.094,'Nickel'),(.088,'Steel'),(.081,'Jet'),(.065,'Ochre'),(.053,'Lead'),(.044,'Steel')]):
            tube((-.027-j*.016,.32,.12*s),r,.024,m,'X',20,.0022)
        steel((-.13,.32,.12*s),(.051,.051,.048),'Graphite',.007)
        # Connect the slim return leads to a shared mounting tray.
        steel((.012,.36,.384*s),(.139,.136,.227),'Graphite',.018)
        steel((-.063,.361,.391*s),(.023,.079,.198),'Jet',.004)
        for j in range(6):steel((-.081,.361,(.334+j*.024)*s),(.017,.07,.011),'Nickel',.002)
        for h in (-1.,1.):
            steel((.076,h*.185,s*.568),(.131,.129,.116),'Steel',.014)
            steel((.003,h*.185,s*.568),(.026,.082,.087),'Tar',.008)
            tube((-.02,h*.185,s*.568),.028,.045,'Steel','X',8,.003)
    trace([(-.124,.32,-.118),(-.164,.32,-.116),(-.195,.32,-.059),(-.195,.32,.074),(-.164,.32,.116),(-.124,.32,.118)],.023,'Rubber',True)
    # Electrical warning strip follows the clearance of the existing bypass marker.
    steel((-.043,-.296,.0),(.114,.038,1.131),'Steel',.01)
    for z in [-.391,-.142,.152,.418]:
        steel((-.114,-.298,z),(.040,.033,.111),'Ochre',.008)
    steel((-.058,0.,-.003),(.087,.332,.086),'Jet',.009)
    text('冷却循环',-.007,-.001,.033,.23,'White',-.104)
    for j in (-1,1):
        steel((-.108,.138*j,-.001),(.011,.015,.026),'Honey',.002)
    if rear:
        # Opposite end faces back into the hall. Only the side connectors change sides.
        # Keep the engraved characters readable in the return direction.
        for obj in parts:
            if 'Text' in obj.name or '笔画' in obj.name:continue
            obj.location.y*=-1.
            if obj.name.startswith('Loom'):
                for v in obj.data.vertices:v.co.y*=-1.
                obj.data.flip_normals()
    return finish('DistrictBack'if rear else'District')
a=cover()
b=cover(True)
b.location=(10.88,0.,0.);b.rotation_euler.z=pi
seal('District')
