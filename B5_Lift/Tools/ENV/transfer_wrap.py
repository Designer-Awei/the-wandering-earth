"""Outer pressure tunnel sleeve and load path to the upper docking yoke."""
from flightkit import *
from reception import over
from passengerkit import decal

def wrap_berth(a):
    m=Mesh()
    # Keep the playable inner skin and collision mesh independent. No solid
    # geometry spans the travel envelope of the two entry leaves.
    for j,x in enumerate((-5.865,-6.818,-7.785,-8.791,-9.796,-10.83,-11.741,-12.747)):
        frame8(m,x,0.,1.894,4.36,4.363,.22,.223,'KeelSteel',.591,.62)
        frame8(m,x-.082,0.,1.894,4.421,4.458,.078,.181,'FrostSteel',.572,.633)
        if j==0 or j==7:frame8(m,x+.121,0.,1.894,4.481,4.473,.122,.143,'SocketGold',.58,.579)
        if not j:continue
        for sign in both():
            for i in range(3):
                m.chamfer((x+.467,sign*(.831+.317*i),3.914),(.727,.297,.153),.041,'ShieldPlate' if j%3 else 'Satin')
            m.chamfer((x+.517,sign*2.019,1.894),(.777,.16,2.74),.028,'ShieldPlate' if j%2 else 'FrostSteel')
            m.box((x+.523,sign*2.121,1.391),(.612,.091,.899),'Recess')
            for i in range(5):
                m.box((x+.521,sign*2.202,1.117+i*.147),(.587,.089,.086),'Satin',rot(-.309*sign,'X'))
            m.box((x+.521,sign*2.151,2.972),(.433,.107,.061),'CabinLed' if j%3 else 'Sodium')
            m.box((x+.499,sign*2.061,.296),(.706,.233,.259),'CowlSteel')
            m.chamfer((x+.521,sign*.671,-.143),(.783,1.213,.151),.071,'KeelSteel')
            m.cyl((x+.441,sign*1.72,3.892),.106,.872,'Iron',11,'X')
            m.cyl((x+.387,sign*1.612,4.117),.091,.857,'Satin',12,'X')
        m.chamfer((x+.517,0.,4.04),(.781,1.337,.201),.056,'KeelSteel')
        for i in range(10):
            m.box((x+.209+.0681*i,0,4.153),(.041,1.121,.073),'Titan')
    for d in both():
        for i,c in enumerate(('Duct','Satin','Iron')):
            m.cyl((-9.312,d*(.724+i*.253),4.167),.101,6.869,c,12,'X')
            m.cyl((-9.312,d*(.723+i*.311),-.354),.125,7.189,c,11,'X')
            m.cyl((-9.312,2.31*d,.42+i*.191),.071,7.214,c,11,'X')
            for x in (-6.416,-7.917,-9.18,-11.431):
                m.cyl((x,d*(.724+i*.253),4.167),.131,.097,'Iron',12,'X')
        m.chamfer((-9.971,d*2.257,2.308),(2.414,.412,1.091),.113,'Iron')
        m.box((-9.92,d*2.483,2.327),(2.207,.056,.693),'CapSeal')
        decal(m,27,(-9.921,d*2.518,2.312),2.1,'Y',-d,lit=True)
    # The closed inner hatch meets a circular hub outboard. Two triangular
    # trusses continue around the shaft to the receiver on the opposite side.
    x=-15.084
    m.cyl((x,0.,1.89),3.311,4.218,'KeelSteel',26,'X',r2=2.813)
    for i in range(10):
        xx=-13.04-i*.441
        m.cyl((xx,0.,1.89),2.972+i*.06,.16 if i%3 else .339,'SocketGold' if i in (0,9) else 'FrostSteel',28,'X')
        if i%2:continue
        for angle in angles(13):
            with m.at(tf((xx,0,1.89),rx=angle)):
                m.chamfer((-.247,.0,2.979+i*.06),(.574,.811,.179),.071,'ShieldPlate')
                m.box((-.241,0.,3.116+i*.06),(.511,.57,.131),'ShaftRib')
    m.cyl((-17.21,0,1.89),2.621,.231,'Iron',28,'X')
    for i,c in enumerate(('Satin','KeelSteel','Titan','Iron','BlackGlass')):
        m.cyl((-17.33-.087*i,0.,1.89),2.39-.317*i,.169,c,24,'X')
    for i in both():
        for z in (-.423,4.763):
            m.beam((-14.763,1.*i,z),(-10.214,14.781*i,z),1.618,1.312,'ShaftRib')
            m.beam((-10.214,14.781*i,z),(8.37,14.732*i,z),1.738,1.128,'FrostSteel')
            m.cyl((-1.168,14.89*i,z+.551),.124,18.966,'Duct',10,'X')
            for k in range(7):
                x=-10.271+k*2.671
                m.chamfer((x+.831,15.467*i,z),(2.623,.869,1.51),.188,'KeelSteel')
                m.box((x+.831,15.967*i,z),(2.367,.151,1.137),'FrostSteel')
                m.box((x+.831,16.061*i,z),(1.337,.074,.312),'Recess')
                if k%3!=1:m.box((x+.831,16.107*i,z),(.782,.044,.104),'CabinLed')
                m.box((x+.831,14.914*i,z+.471),(2.311,1.68,.3),'ShieldPlate')
        for j in range(7):
            x=-10.256+2.637*j
            m.beam((x,14.78*i,-.37),(x+2.646,14.807*i,4.768),.473,.427,'CowlSteel')
            m.beam((x,14.97*i,4.782),(x+2.621,14.963*i,-.37),.414,.383,'Satin')
            m.rod((x,14.783*i,-.67),(x,14.783*i,4.819),.189,'Iron',10)
        for j in range(5):
            y=1.+j*2.731
            x=-14.763+j*.891
            m.beam((x,y*i,-.41),(x+.871,(y+2.723)*i,4.81),.486,.413,'FrostSteel')
            m.beam((x-.34,y*i,4.782),(x+.651,(y+2.761)*i,-.433),.311,.237,'Titan')
            m.cyl((x,y*i,1.897),.264,5.821,'Iron',9)
        m.chamfer((-10.584,14.81*i,1.94),(3.471,3.391,8.049),.694,'KeelSteel')
        m.chamfer((-10.584,14.81*i,1.79),(3.689,3.484,6.229),.689,'FrostSteel')
        for j in range(4):
            m.cyl((-10.533,14.81*i,6.236),.521+.317*j,.183+j*.294,'Iron' if j%2 else 'Duct',16)
        for j in range(6):
            m.box((-8.717,14.617*i,-.321+j*.769),(.226,2.314,.673),'Iron')
            m.box((-8.588,14.617*i,-.346+j*.769),(.138,1.916,.187),'WindowsLit' if j%2 else 'Satin')
        m.cyl((-10.527,14.81*i,7.738),.173,3.469,'SteelCable',10)
        m.cyl((-10.527,14.81*i,9.466),.191,.321,'StopLight',10)
    a.part('ExchangeFrame',m,.015,1)
    over(a,'ExchangeFrame')
