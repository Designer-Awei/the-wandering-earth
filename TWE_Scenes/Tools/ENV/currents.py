"""Procedural optical thickness, heated boundary filaments, knots for the tidal ribbons.
Each output channel is scalar data, lit separately in UE. The RGB data is not a sky plate.
"""
from fields import *
def stream():
    # Downstream distance and transverse coordinate relative to the primary shear layer.
    g=Grid(4096,2048,9107)
    x,y=g.X,g.Y
    s=np.clip((x-.106)/.849,0.,1.)
    taper=.81*np.exp(-6.6*s)+.022+.047*(1.-s)+.061*ss(.68,.99,s)
    curve=.504+.077*np.sin(4.37*s-1.39)*np.sin(s*math.pi)+.018*np.sin(s*10.17)
    # Advect a multi-octave density field into long rolls.
    u=x.copy()
    v=y.copy()
    for cx,cy,spin,r in [(.132,.432,2.21,.094),(.236,.537,-2.16,.053),(.079,.616,2.02,.059),(.211,.44,2.131,.041),(.276,.339,-1.5,.053),(.313,.491,-1.26,.037),(.24,.482,-1.35,.073),(.332,.431,.99,.032),(.516,.511,-1.39,.032),(.669,.491,.83,.028),(.907,.52,1.65,.021)]:
        dx=(u-cx)*1.91;dy=v-cy
        angle=spin*np.exp(-2.11*(dx*dx+dy*dy)/(r*r))
        u+=.524*(dx*(np.cos(angle)-1)-dy*np.sin(angle))
        v+=dx*np.sin(angle)+dy*(np.cos(angle)-1)
    u+=.0071*g.fbm(19,20,.69,6,u,v)
    v+=.0147*g.fbm(17,15,.61,7,u,v)
    wind=g.fbm(11,16,.69,8,u,v)
    b=g.fbm(21,36,.691,7,u+.118*v,v+.0041*wind)
    fine=g.fbm(67,173,.71,6,u,v+.0048*b)
    bright=g.fbm(23,311,.541,4,u,v+.0091*wind+.0032*b)
    folds=g.fbm(19,47,.74,7,u,v+.0061*bright)
    height=y-curve+(wind*.058+b*.0171+fine*.0093)*taper+.0056*wind*(.5+s)
    r=height/(taper+.002)
    # Filamenting convection at the illuminated edge, a softer turbulent shadow below it.
    front=r+.144-.066*np.sin(22.*x)-.039*folds
    knots=ss(-.7,1.6,wind*.431+folds*.59+fine*.77+bright*.196)
    shear=np.exp(-np.abs(front)*12.2)+.38*np.exp(-np.abs(r-.216+wind*.036)*22.1)
    body=np.exp(-np.maximum(-r-.139,0)*21.-np.maximum(r+.151,0)*4.731)
    mist=np.exp(-5.3*np.abs(r))*.16
    mass=(.15+knots*.761+ss(.13,1.73,folds+.78*b)*.316)*body+mist
    detail=shear*(.092+knots*.624+.33*ss(-.13,1.194,b+fine*.547))
    # Narrow pulled wisps survive beyond the brightest region.
    threads=np.zeros_like(mass)
    for i in range(11):
        a,f=g.rng.uniform(-1.7,1.7),g.rng.uniform(4.,27.)
        d=r+(.423*a+.198*np.sin(s*f+a*1.89))*(.321+.676*s)
        intensity=np.exp(-np.abs(d)*g.rng.uniform(13.,55.))
        threads+=intensity*ss(-.58,1.26,b*.714+bright*.26+np.sin(i+s*f))*.437
    hot=np.clip((folds*.186+.411*fine+.317*bright+.061*wind+.408)*shear*.753,0,1)+.63*threads
    band=ss(0,.101,x)*(1.-ss(.954,1.,x))*ss(.0,.142,y)*(1.-ss(.893,1.,y))
    store('ORB_Shear_Mask',np.sqrt(np.clip(mass*band,0,1)),np.sqrt(np.clip((detail+.437*threads)*band,0,1)),np.sqrt(np.clip(hot*band,0,1)))
if __name__=='__main__':stream()
