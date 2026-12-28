"""Blender source for a three-rail on-board foldout, laminated screen and lens housing.
The 174x101 cm active surface is dynamically drawn in the Orbit map. Local -X faces the camera.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import *
def post():
    # Mounts bridge the chamfered inner pressure door to the display backplane.
    for s in (-1.,1.):
        for k in (-1.,1.):
            z=.446*k;y=.696*s
            steel((1.096,y,z),(.218,.258,.219),'Steel',.023)
            steel((1.016,y,z),(.037,.234,.166),'Graphite',.008)
            steel((.664,y,z),(.741,.142,.136),'Jet',.026)
            steel((.704,y+s*.068,z),(.541,.016,.089),'Nickel',.005)
            steel((.266,y,z),(.322,.124,.104),'Lead',.013)
            for x in (.398,.962):
                tube((x,y,z),.108,.052,'Rubber','X',32)
                tube((x+.027,y,z),.102,.021,'Ochre','X',24)
            for j in range(2):
                tube((.677,y-.136*s,z+.061*j-.026),.019,.734,'Steel','X',20)
    for i in range(3):
        y=.458-.071*i
        trace([(.154,y,.412),(.373,y,.272),(.519,y,-.072),(.716,y-.065,-.091),(.845,y-.206,-.124),(1.223,y-.092,-.126)],.018,'Ochre'if i==2 else'Rubber',True)
    steel((.159,0.,-.022),(.149,1.892,1.086),'Graphite',.052)
    steel((.082,0.,-.021),(.065,1.979,1.284),'Nickel',.022)
    steel((.051,0.,-.021),(.091,1.944,1.253),'Jet',.026)
    # Display recessed 16 mm with enough space for letter- or pillar-boxing.
    steel((.016,0.,0.),(.023,1.778,1.054),'Tar',.009)
    for s in (-1.,1.):
        y=s*.907
        steel((.015,y,.0),(.062,.067,1.086),'Rubber',.012)
        steel((.008,y,.0),(.049,.042,1.062),'Steel',.007)
        steel((-.018,y,.173),(.004,.011,.549),'Lead',.0008)
        for z in [-.434,-.148,.486]:
            tube((-.024,y,z),.014,.01,'Tar','X',24)
            tube((-.027,y,z),.008,.009,'Nickel','X',6)
        for z in [.474,-.498]:
            steel((-.001,s*.976,z),(.116,.09,.119),'Jet',.015)
            tube((-.038,s*.982,z),.045,.087,'Steel','X',24)
            tube((-.084,s*.982,z),.041,.017,'Tar','X',24)
            tube((-.093,s*.982,z),.028,.013,'Nickel','X',12)
        tube((-.09,.979*s,-.011),.022,.968,'Ochre','Z',24)
        steel((.007,0.,s*.527),(.054,1.747,.034),'Steel',.008)
        for j in range(5):
            tube((-.023,(j-2)*.405,s*.526),.0051,.006,'Jet','X',6,.0006)
    steel((-.008,.0,-.602),(.066,1.906,.115),'Graphite',.016)
    steel((-.012,.0,.57),(.077,1.906,.078),'Steel',.009)
    steel((-.051,-.636,.57),(.008,.535,.065),'Tar',.0007)
    text('舱外影像    /    EVA  03',-.634,.568,.028,.473,'White',-.058)
    text('OBS   04',.722,.572,.024,.261,'Lead',-.055)
    # Coaxial optical relay, pin contacts, a recessed label, two locking tabs.
    for r,depth,m in [(.043,.063,'Jet'),(.032,.071,'Nickel'),(.027,.076,'Tar'),(.019,.082,'BlueHot'),(.015,.085,'Jet')]:
        tube((-.028,0.,.567),r,depth,m,'X',32)
    text('站内存储',-.71,-.601,.029,.18,'White',-.044)
    for j in range(4):
        steel((-.046,-.512+j*.045,-.6),(.015,.021,.016),'BlueHot'if j==0 else'Lead',.003)
    steel((-.046,-.136,-.609),(.012,.381,.029),'Jet',.003)
    steel((-.051,-.136,-.609),(.013,.339,.005),'Nickel',.001)
    for j in range(28):
        steel((-.042,.19+.0142*j,-.602),(.006,.006,.048),'Jet',.001)
    for j in range(2):
        y=.683+j*.125
        steel((-.047,y,-.603),(.018,.107,.067),'Tar',.004)
        steel((-.058,y,-.603),(.031,.083,.052),'Ochre' if j==0 else'Lead',.009)
        for k in range(4):steel((-.074,y-.021+k*.014,-.604),(.006,.005,.031),'Steel',.001)
    # This is a low luminance standby mark behind the active panel.
    text('等待舱外影像',0.,.021,.031,.322,'Lead',.002)
    text('PERSONAL  LINK    /    03',0.,-.039,.016,.371,'Steel',.002)
    return finish('Lightbox')
a=post()
seal('Lightbox')
