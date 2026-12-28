"""Orbital field components. The body, cloud and optical shells are real layered meshes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface import *
# Deliberate lens-space scale; natural parallax on trusses, effectively fixed bodies.
EARTH=(4550.,1480.,-7680.)
ER=7410.
JUPITER=(8150.,-6040.,4960.)
JR=5570.
def worlds():
    a=Asset('ORB-03','Environments','Pair')
    for key,sh,tex in [('Terra','Terra',{'SurfaceMap':'T_ORB_Earth.jpg','CityMap':'T_ORB_Night.jpg','CloudMap':'T_ORB_Clouds_Mask.jpg','Wisps':'T_ORB_Cloud_Field.png'}),('Cirrus','Cirrus',{'CloudMap':'T_ORB_Clouds_Mask.jpg','Wisps':'T_ORB_Cloud_Field.png'}),('Atmos','Atmos',{}),('Jove','Jove',{'SurfaceMap':'T_ORB_Jupiter.png','Eddies':'T_ORB_Perijove.jpg','Vorticity':'T_ORB_Vortex.jpg'}),('Aerosol','Aerosol',{}),('Field','Field',{'Artwork':'T_ORB_Starfield.png'}),('Visor','Visor',{'Artwork':'T_ORB_HUD.png'})]:
        palette(key,'ffffff',0,.6,1,shader=sh,maps=tex)
    for style,sun,flux in [('Storm',(.746,.344,.584),1.621),('Cradle',(.954,.281,.084),2.671),('Oceans',(-.381,.173,.921),1.85),('Orbit',(.888,.381,.279),1.)]:
        for key in (['Jove','Aerosol'] if style=='Storm' else ['Field'] if style=='Orbit' else ['Terra','Cirrus','Atmos']):
            params={'Field':dict(StarPower=.856,Night=1.),'Terra':dict(SeaGain=flux),'Cirrus':dict(Coverage=1.154),'Atmos':dict(Limb=flux),'Jove':dict(Flux=flux,Storm=1.),'Aerosol':dict(Limb=.872)}
            palette(style+key,'ffffff',0,.6,1,shader=key,maps=P[key]['maps'],vector={'Sun':sun},scalar=params[key])
    # A 100 m local reference radius keeps the FBX precision independent of planetary scale.
    for key,n,h in [('Terra',352,176),('Cirrus',352,176),('Atmos',352,176),('Jove',384,192),('Aerosol',384,192),('Field',80,40)]:
        m=Mesh()
        m.ball(ZERO,(100,100,94.6 if key in ('Jove','Aerosol') else 100),key,n,h,key=='Field')
        size={'Terra':ER,'Cirrus':ER*1.0013,'Atmos':ER*1.0059,'Jove':JR,'Aerosol':JR*1.008,'Field':19750}[key]
        if key=='Field': pos=ZERO; pose=tf(pos,.32,.54,.147)
        elif key in ('Jove','Aerosol'):pos=JUPITER;pose=tf(pos,-.58,.54,-1.638)
        else: pos=EARTH;pose=tf(pos,.154,-.546,-1.342)
        a.one(key,m,pose@Matrix.Scale(size/100,4),shade=False,movable=True)
    from ribbons import orbit_ribbons,crisis,escape
    orbit_ribbons(a,EARTH,ER,JUPITER,JR)
    crisis(a)
    escape(a)
    from regolith import lunar
    lunar(a)
    P['Terrestrial']['scalar']['SeaDrop']=.656
    P['CradleAtmos']['scalar']['Arc']=1.
    P['CradleTerra']['scalar']['Deep']=.456
    P['CradleAtmos']['vector']['Sun']=(.716,.574,.352)
    a.finish(((4000,0,-2186),11800))
if __name__=='__main__':
    worlds();save_palette()
