"""Five-second camera blocks used in the orbital environment and prop previews."""
from film_rig import *
def materials(take):
    return ['Terra','Cirrus','OceansTerra','OceansCirrus','CradleTerra','CradleCirrus','DuskTerra','DuskCirrus','TidesTerra','TidesCirrus','Capture','Rarefied','Strike','PlasmaBurst','VenusLight','DebrisVeil','Tidal','TidalSub','Tail','Transfer','TransferThin','Roche','RocheSub','Ignition','IgnitionSub','Ejecta','Fluorescence','JovianGlow','CoreGlow','EmberMoon','BlueHot','IonJet']
def pose(r,take,t):
    q=timing(t,.37)
    for prefix in ('','Geo_','Fly_','Arc_'):
        r.delta(prefix+'Spin_Habitat',dr=(0,14.66*(q-.52),0))
        r.delta(prefix+'Spin_Collector',dr=(0,-8.71*(q-.52),0))
    r.delta('Meter',dr=(13.51*sin(3.31*t-.486),8.739*sin(3.42*t),17.*cos(5.38*t)))
    if take=='ORB-01':
        v=fade(.036,.52,t)
        for sign,suffix in [(1,'L'),(-1,'R')]:
            r.delta('Shutter_'+suffix,dp=(0,sign*1.443*(v-1.),0))
        a=((-3.08,.37,1.438),(-.05,.02,1.777),71.1,3.5)
        b=((-2.377,.817,1.659),(3.734,-.16,1.787),88.,-3.19)
        c=((.037,.168,1.742),(11.521,-.883,2.011),86.,-5.087)
        r.cam('Threshold',curve(a,b,c,q))
    elif take=='ORB-02':
        r.scalar('BlueHot','Thrust',.117+1.643*fade(.031,.347,t))
        r.scalar('CoreGlow','Coverage',.114+.886*fade(.016,.364,t),'Fly_DriveHalo')
        r.cam('Flight',mix(r.view('Outbound'),r.view('Flight'),q))
    elif take=='ORB-03':
        # The loose end of the tether remains visible off the unoccluded viewing axis.
        r.cam('ShearLook',mix(r.view('Inboard'),r.view('CloseRim'),q))
    elif take=='ORB-08':
        a=((1.932,-1.071,1.847),(1.298,-1.733,1.702),46.,-4.76)
        b=((1.858,.739,1.796),(1.928,-1.766,1.448),86.,-.7)
        c=((1.754,-.736,1.407),(2.316,-1.398,1.248),47.,6.93)
        r.cam('Meter',curve(a,b,c,timing(t,.846)))
    elif take=='ORB-Perijove':
        r.cam('Perijove',mix(r.view('Distances'),r.view('Perijove'),q))
    elif take=='ORB-Axial':
        r.cam('Shaft',mix(r.view('Ark'),r.view('Shaft'),q))
    elif take=='ORB-Ejecta':
        for i in range(15):
            r.delta(f'Wreck_{i:02d}',dp=(.22*t*(i%6),.456*t*sin(i*3.18),.194*t*cos(i*2.17)),dr=((23.+sin(i)*12.)*t,11.544*t*cos(i*13.),13.*(t-.5)))
        r.cam('Ejecta',mix(r.view('Ashfall'),r.view('Ejecta'),q))
    elif take=='ORB-Visor':
        r.adjust('HUD',position=(-1.104+q*2.207,.568-1.527*q,.227*sin(pi*t)),target=(0,.72-.741*q,-.4+1.62*q),dfov=.6-.812*q,droll=5.62*(q-.51))
    elif take=='ORB-Clouds':
        r.cam('Bands',mix(r.view('Bands'),r.view('Cloudbank'),q))
    elif take=='ORB-Coast':
        r.cam('Cliff',mix(r.view('Fogbank'),r.view('Devil'),q))
    elif take=='ORB-Release':
        r.cam('Threshold',curve(r.view('Threshold'),r.view('EVA'),r.view('Glass'),q))
    elif take=='ORB-Note':
        r.cam('Keepsake',mix(r.view('Leaflet'),r.view('Keepsake'),q))
    else:raise KeyError(take)
