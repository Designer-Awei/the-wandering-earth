"""A reusable civilian weather ship. Axial body shared with the two smaller scouts.
The shuttle's local nose is +Z, ventral thermal tiles are on the -X side.
"""
from flightkit import *
def fair_wing(m,sign):
    # Continuously tapered foil surface. Slight tail sweep and banked tips,
    # exposing a scorched underside and a cooler upper leading edge.
    def pos(t,s,k,off=0.):
        root=1.18+6.79*t
        lead=5.147-13.481*t+2.627*t*t
        tail=-7.321-.677*t+.612*sin(pi*t)
        h=(.573-.47*t)*(.229+.866*sqrt(max(0.,1.-(2.*s-1.)**2)))
        x=.027+.431*t**3+.183*t-.11*s+k*(h+off)
        return (x,root*sign,tail+(lead-tail)*s)
    # The leading edge, heat gutters, aft elastomer strips and the inspection
    # doors follow the foil in its own coordinates. No floating labels.
    rows=(0.,.021,.118,.191,.205,.327,.372,.381,.614,.627,.746,.807,.895,.915,.941,.977,1.)
    lines=(0.,.019,.121,.147,.182,.231,.274,.296,.49,.513,.722,.871,.91,.956,.979,1.)
    for k in both():
        n=len(rows);v=[];faces=[];colors=[]
        for i,s in enumerate(lines):
            for j,t in enumerate(rows):
                v.append(pos(t,s,k))
                if i==0 or j==0:continue
                a=i*n+j
                faces.append((a-n-1,a-n,a,a-1)[::k*sign])
                c='Chalk' if k>0 else 'CowlSteel'
                if i<3:c='BasaltTile'
                if i in (3,7):c='Iron'
                if i>11:c='Oxidized' if k>0 else 'BasaltTile'
                if j in (2,5,10,13):c='Ceramide' if k>0 else 'Oxidized'
                if j in (4,7,9,14):c='CowlSteel' if k>0 else 'Petrol'
                if i in (6,8) and j>7:c='Livery' if j<14 else 'DriveGold'
                if j>14:c='BasaltTile' if i<5 else 'Livery'
                if i==14:c='Inconel'
                colors.append(c)
        m.add(v,faces,colors,smooth=True)
        for row in (.21,.372,.62,.899):
            l=[pos(row,s,k,.026) for s in lines[:-2]]
            m.tube(l,.028 if row>.3 else .046,'Etched',6)
        for q in (.28,.75):
            l=[pos(t,q,k,.02) for t in rows[:-1]]
            m.tube(l,.021,'CapSeal',6)
    for i in (0.,1.):
        l=[pos(i,s,1) for s in lines]
        r=[pos(i,s,-1) for s in lines]
        for a,b,c,d in zip(l,l[1:],r,r[1:]):
            m.add([a,b,d,c],[(0,1,2,3)[::sign if i==0 else -sign]],'Inconel')
        for t in (0.,1.):m.tube([pos(s,t,1) for s in rows],.084 if t else .151,'ShaftRib',8)
    # Tip beacons and broad thermal tracks.
    m.rod((.54,7.89*sign,-8.18),(.695,7.941*sign,-5.43),.243,'CowlSteel',12,.097)
    m.cyl((.541,7.89*sign,-8.212),.168,.134,'Sodium',12)
    m.cyl((.58,7.912*sign,-7.55),.266,.217,'Livery',12)

def systems(m):
    # Canopy rail and two sensor blisters. Shape cues matter at ~100 pixels.
    m.ball((-1.341,0.,2.74),(.81,.879,3.311),'BasaltTile',28,17)
    m.ball((-1.527,0.,3.782),(.617,.782,2.213),'BlackGlass',26,16)
    for i in range(3):
        z=2.197+i*1.301; r=.736-.13*abs(i-.57)
        m.rod((-2.06+.121*i,-r,z),(-2.06+.121*i,r,z),.054,'Oxidized',11)
    for j in range(11):
        z=-5.421+j*.59
        m.box((-1.73,0.,z),(.116,1.091,.473),'Oxidized' if j!=4 else 'Livery')
        m.box((-1.82,.0,z),(.092,.121,.461),'Inconel')
    for sign in both():
        m.rod((-1.68,.811*sign,.641),(-1.274,.717*sign,5.963),.074,'Satin',9)
        m.rod((-1.611,.511*sign,-5.824),(-1.687,.551*sign,.721),.069,'Inconel',10)
        with m.at(tr((-.164,2.133*sign,-4.56))):
            m.lathe([(.051,-4.31),(.693,-4.12),(1.01,-3.617),(1.137,-2.16),(1.019,.861),(.834,2.617),
                     (.657,3.283),(.617,4.374),(.373,4.679),(.037,4.979)],'Ceramide',29,closed=False)
            for k in range(9):
                m.cyl((0,0,-2.43+.37*k),1.143-.0164*k,.08,'Iron',28)
            m.cyl((0,0,.549),1.047,.722,'Livery',29)
            m.cyl((0,0,-2.741),1.141,.279,'Inconel',23)
            for i in range(8):
                y=(i-3.5)*.141
                x=-sqrt(1.29-y*y)
                m.box((x,y,-.868),(.092,.087,2.686),'ShaftRib' if i%3 else 'Oxidized')
        for j in range(3):
            with m.at(tf((-.32,sign*(3.416+j*1.441),-6.061),ry=-.061)):
                m.cyl((0.,0.,.0),.171,3.59,'CowlSteel',11,r2=.069)
                m.cyl((0.,0.,-1.17),.217,.584,'CapSeal',11,r2=.161)
        with m.at(tr((-.067,sign*1.72,-9.167))):
            for phi in angles(24):
                with m.at(rot(phi)):
                    m.beam((.898,0.,-.371),(1.044,0.,.957),.133,.076,'Oxidized')
            m.ring((0.,0.,-.261),.721,.98,.229,'Inconel',36)
            m.ring((0.,0.,-.42),.672,.739,.283,'AlpineArc',32)
            m.cyl((0.,0.,-.52),.561,.127,'WhiteTube',32)
        # Tall dorsal stabilisers taper back from the streamlined service spine.
        with m.at(tf((.629,sign*2.95,-5.19),rx=pi*.5)):
            m.extrude([(0.,-2.363),(.21,2.76),(2.493,-.982),(2.821,-2.611)],-.114,.114,'Oxidized')
            m.rod((2.317,-1.051,0.),(2.607,-2.571,0.),.136,'Livery',9)
    m.cyl((0.,0.,7.),.827,.467,'Iron',24,r2=.764)
    m.cyl((0.,0.,7.22),.77,.101,'DriveGold',22,r2=.69)
