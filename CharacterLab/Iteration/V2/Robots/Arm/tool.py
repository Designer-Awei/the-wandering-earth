"""Replaceable keyed coupler, stereo range head, electric parallel vice.
All placements in flange or carriage coordinates. All dimensions in mm.
"""
from geometry import *
from foundation import outlet,louvres
# Vision block looks diagonally into the closing gap, with two different apertures.
OPTIC=T(133,-208,66)@Z(23.6)@Y(8.5)@NOSE
def coupler():
    u=Unit('Flange','40_Toolchanger',NOSE)
    # Proximal machined taper and locking crown.
    u.drum(T(0,0,-1),103,14,'steel',1.6,56)
    u.drum(T(0,0,11),109,7,'seal',1.35,56)
    u.drum(T(0,0,16),112,26,'graphite',3.,56,segments=2)
    u.drum(T(0,0,40),107,11,'steel',1.35,56)
    u.drum(T(0,0,49),101,9,'seal',1.15,56)
    u.drum(T(0,0,57),112,24,'ochre',2.1,56)
    u.drum(T(0,0,79),110.,15,'iron',1.4,56)
    u.drum(T(0,0,92),104.,20,'graphite',2.6,48)
    u.drum(T(0,0,108),115.,11,'steel',1.5,48)
    for k in range(8):
        t=u.new(Z(k*45)@T(108.5,0,27.5)@NOSE)
        t.bolt(I,7.6,'steel','socket',washer=False)
        t=u.new(Z(k*45+22.5)@T(110,0,67)@NOSE)
        t.plate(T(0,0,-1),38,13,3.,'iron',3.,.55)
        for x in (-12,12):t.bolt(T(x,0,2),2.6,'bright','pin',False)
    # Manual unlock indicators beneath guard rails, secondary ports and keyway.
    for sign in (-1,1):
        f=Unit('Flange','41_Release',T(48,sign*102,0)@(NEAR if sign<0 else FAR))
        f.plate(I,70,72,16,'iron',12.,1.8)
        f.plate(T(0,0,14),56,64,7,'seal',9.,1.)
        f.drum(T(0,0,20),18,7,'steel',1.,24)
        f.drum(T(0,0,25),14,9,'safety',2.,24)
        for e in (-1,1):f.box((0,e*26,26),(46,6,17),'graphite',.96,2.)
    # Controller trunk. Axis of reach is +X, fingers approach one another along Z.
    u=Unit('Flange','42_Linear_drive',T(114,0,0)@NOSE)
    u.plate(I,203,357,23,'graphite',36,3.9,3,2)
    u.plate(T(0,0,21),208,358,7,'seal',31,1.4,3)
    u.plate(T(0,0,26),217,374,54,'ochre',31,4.25,3,2)
    u.plate(T(0,0,76),219,370,13,'iron',27,1.8,3)
    u.plate(T(0,0,87),201,366,13,'seal',18,1.6,3)
    u.plate(T(0,0,99),194,359,16,'graphite',15,2.25,3)
    for e in (-1,1):
        # Recirculating roller tracks. Two exposed polished ways with centre key.
        w=u.new(T(e*64,0,112))
        w.plate(I,35,340,10,'black',5.,1.)
        w.plate(T(0,0,9),30.,339,8,'steel',4.,.85)
        w.plate(T(0,0,16),17.,336,5,'rod',3.,.68)
        w.plate(T(0,0,20),21.,334,7,'steel',3.,.83)
        for y in (-143,-102,-51,0,51,102,143):
            w.drum(T(0,y,26),4.2,1.25,'soot',.25,10)
            w.drum(T(0,y,27.12),2.6,.35,'washer',.07,6)
        w=Unit('Flange','43_Slider_guards',T(170,106*e,0)@(NEAR if e<0 else FAR))
        w.plate(T(0,0,-9),62,271,15,'graphite',10,1.8,2)
        w.plate(T(0,0,5),58,261,6,'iron',10.,1.,2)
        w.studs(T(0,0,10.5),33.,228.,4.25,'bright','slot',washer=False)
        w.label(T(0,0,11.44),48,178,'travel')
        # Centre rack inspection side.
        w=u.new(T(0,e*170,113))
        w.studs(T(0,0,1),175,9,3.3,'bright','pin',washer=False)
        w.plate(T(0,e*3,0),121,13,14,'iron',3.5,1.25)
        w.box((0,e*3,14),(84,9,4),'rubber',1.,2.,1)
    u.plate(T(0,0,112),51,314,11,'black',4.,1.)
    for i in range(-15,16):u.box((0,i*10,123),(43,4,6),'washer',.56,1.,1)
    # Rigid feed ports on the upper and lower faces.
    u=Unit('Flange','44_Gland_box',T(166,4,178))
    u.plate(I,81,144,17,'graphite',10,1.9)
    u.plate(T(0,0,16),75,138,7,'seal',9.,.8)
    u.studs(T(0,0,21.5),53,117,4.5,'bright','socket',washer=False)
    for y in (-39,0,39):outlet(u.new(T(0,y,21.4)),13.9,'steel','seal',0)
    u=Unit('Flange','44_Gland_box',T(166,-3,-181)@DOWN)
    u.plate(I,74,154,13,'iron',11,1.7)
    u.plate(T(0,0,12),65,149,12,'charcoal',10.,1.3)
    u.label(T(0,0,24.5),52,99,'travel')
    u.studs(T(0,0,23),46,124,4.8,'bright','slot',washer=False)
def jaw(name):
    # Plane z=-46 is the working inset, preserving a named clearance in motion.py
    u=Unit(name,'60_Carriage_'+name)
    u.plate(T(22,0,0)@NOSE,175,82,30,'iron',7,2.6,2,2)
    for e in (-1,1):
        u.box((20,e*64,0),(13,47,83),'steel',1.1,3.,2)
        u.box((14,e*64,-.05),(8,36,83.2),'seal',.78,2.,2)
        u.box((39,e*89,-1),(20,5,49),'steel',.8,2.,1)
        u.bolt(T(37,e*91,0)@(NEAR if e<0 else FAR),5.6,'washer','socket',False)
        u.bolt(T(52,e*70,0)@NOSE,9.8,'steel','socket',True)
    u.plate(T(48,0,0)@NOSE,121,79,12,'seal',9.,1.6)
    u.plate(T(58,0,0)@NOSE,118,78,19,'steel',9.,2.25)
    for v in (-1,1):u.bolt(T(75,v*47,0)@NOSE,7.1,'iron','socket',False)
    # Raked steel shoe transitions to an exchangeable vise jaw.
    outline=[(73,-34),(112,-34),(158,-22),(262,-22),(278,-9),(278,17),(259,31),(184,31),(136,42),(86,42),(73,32)]
    u.extrude(T(0,39,0)@NEAR,outline,78,'graphite',3.25,2)
    for e in (-1,1):
        v=u.new(T(0,-e*39,0)@(NEAR if e==1 else FAR))
        path=[(e*x,y) for x,y in [(92,-20),(109,-20),(160,-9),(234,-9),(238,16),(186,16),(138,27),(92,27)]]
        v.extrude(T(0,0,-.35),path,2.75,'seal',.72)
        path=[(e*x,y) for x,y in [(95,-14),(109,-14),(160,-3),(222,-3),(222,9),(181,9),(136,21),(95,21)]]
        v.extrude(T(0,0,2.),path,3.45,'iron',.95)
        v.bolt(T(e*110,4,5),5.8,'washer','socket',False)
        v.bolt(T(e*196,3.6,5),5.2,'steel','pin',False)
        v.bolt(T(e*258,6.,-.05),8.2,'bright','socket',True)
    u.plate(T(218,0,-18)@DOWN,117,109,11,'steel',7.,1.5)
    u.plate(T(218,0,-28)@DOWN,113,105,10,'rubber',6,1.15)
    # Coarse machined grip teeth running across pad width, not a flat painted texture.
    for k in range(9):
        u.plate(T(169+k*12.2,0,-37.4)@DOWN,8.,102.,8.6,'rubber',2.,1.65,1)
    for x in (175,238):
        u.drum(T(x,0,28.8),11.5,3.,'seal',.65,16)
        u.bolt(T(x,0,31.2),7.75,'steel','socket',False)
    u.plate(T(263,0,0)@NOSE,76,23,18,'washer',5.,1.5,2)
    u.label(T(281.46,0,0)@NOSE,65,15,'jaw')
def vision():
    # Anti-vibration stanchion with parallel stiffeners, rear access and two optics.
    u=Unit('Flange','46_Optical_mount')
    u.box((131,-119,58),(87,46,139),'iron',4.3,12.,3)
    u.box((113,-152,58),(67,54,129),'graphite',3.3,10.,2)
    u.box((103,-173,60),(73,56,115),'seal',4.,12.,3)
    u=Unit('Flange','47_Optical_head',OPTIC)
    u.plate(T(0,0,-47),137,154,19,'iron',27.,3.,3)
    u.plate(T(0,0,-31),146,163,8,'seal',26,1.2,3)
    u.plate(T(0,0,-24),151,170,52,'ochre',24.,3.75,3,2)
    u.plate(T(0,0,26),150,169,8,'seal',25,1.2,3)
    u.plate(T(0,0,32),144,163,17,'charcoal',23.,2.75,3,2)
    u.studs(T(0,0,48),112,124,5.3,'steel','socket',washer=False)
    # Coaxial light ring and polarizer, with physically recessed front window.
    v=u.new(T(6,19,48))
    v.drum(I,46,8,'iron',1.,44,bore=29.)
    v.drum(T(0,0,5.5),44,8.5,'seal',1.,44,bore=38.)
    v.drum(T(0,0,6),31,14,'iron',1.3,40,bore=25.)
    v.drum(T(0,0,10),27,8,'black',.81,40,bore=21.)
    v.drum(T(0,0,1.5),26,10,'lens',.7,36)
    v.dial(T(0,0,8.55),31.5,38.7,'illum',56)
    v.light(T(0,0,12.),21.9,'glass',44)
    v.dial(T(0,0,20.35),25,29.1,'iris',44)
    v=u.new(T(-14,-44,48))
    v.drum(T(0,0,-1),18.8,12.4,'iron',1.25,28)
    v.drum(T(0,0,10.4),16.7,4.7,'seal',.8,28,bore=11.6)
    v.light(T(0,0,12.3),12.,'glass',28)
    u.plate(T(25,-44,48),32.,23.,5.,'graphite',4.,.66)
    u.label(T(25,-44,53.35),24.,12.,'scan')
    # Side diagnostic window visible to the operator.
    for sign in (-1,1):
        w=u.new(T(sign*74,0,0)@(NOSE if sign>0 else TAIL)@Z(90))
        w.plate(T(0,0,-2),47,124,6,'graphite',5.,.82)
        w.plate(T(0,0,2.4),37,112,4,'seal',4.,.7)
        for i,tag in enumerate(('live','off','idle')):
            w.label(T(0,33-i*18,6.9),20,7,tag)
        w.label(T(0,-26,6.85),24.,25.,'pixel')
    u.plate(T(0,0,-61),98,114,17,'charcoal',14.,2.1)
    u.studs(T(0,0,-60)@DOWN,76,92,5.,'steel','socket',washer=False)
    for y in (-20,20):
        outlet(u.new(T(-16,y,-60)@DOWN),12.,'washer','seal',0)
    louvres(u.new(T(18,0,-61)@DOWN),27,73,7)
def build():
    coupler();vision()
    for name in JAWS:jaw(name)

