"""Shared hard surface finishes and hardware. Procedural, original parts."""
from kit import *
palette('Alloy','a3abb1',.64,.33)
palette('IcePaint','b4bdbd',.42,.48)
palette('Storm','506578',.61,.39)
palette('Rescue','da5425',.43,.44)
palette('Cherry','b0311a',.54,.39)
palette('Navy','182639',.55,.38)
palette('Tar','0d1116',.03,.67)
palette('Lead','303839',.69,.38)
palette('Burnish','734a36',.77,.4)
palette('Brass','b07d46',.79,.3)
palette('Tin','d1d9e0',.9,.18)
palette('Snow','d4dee5',0,.82)
palette('Polar','aabfcd',.03,.55)
palette('Cold','c2ecff',0,.25,7)
palette('Day','fff5d8',0,.3,9)
palette('Halogen','fff0bc',0,.28,28)
palette('Azure','279aff',0,.28,6)
palette('Green','2cffe0',0,.3,3)
palette('Honey','ff8a18',0,.26,5)
palette('Glass','315977',.34,.13,.04,opacity=.32)
palette('Smoke','142333',.77,.16)
palette('Seal','070e16',.06,.54)
palette('Brine','597483',.2,.26)
palette('Fabric','3a454f',.0,.79)
palette('Paint','ffffff',.24,.49,0,'T_SH_Paint.png')
palette('Panel','ffffff',.03,.45,1.25,'T_SH_Panel.png')
palette('Stencil','ffffff',.12,.5,0,'T_SH_Stencil.png',alpha=True)
palette('Lamp','ffffff',0,.28,2.65,'T_SH_Lamp.png',alpha=True)
def atlas(m,i,p,right,up,name='Paint'):
    # 4 columns, 8 rows. Top-left is index 0.
    x=i%4*.25; y=1-i//4*.125
    m.card(p,right,up,name,(x+.0009,y-.1241,x+.2491,y-.0009))
def screen(m,i,p,right,up):
    x=i%2*.5;y=1-i//2*.25
    m.card(p,right,up,'Panel',(x+.002,y-.248,x+.498,y-.002))
def bolts(m,p,r,n,size=.015,h=.02,c='Nickel',phase=0):
    with m.at(tr(p)):
        for a in angles(n,phase): m.cyl(circle(r,a),size,h,c,6)
def vent(m,p,w,h,n,c='Lead',rim='Steel',facing=I):
    # Local frame. The outer face looks down +X.
    with m.at(tr(p)@facing):
        m.box(ZERO,(.047,w,h),rim)
        m.box((.026,0,0),(.014,w*.96,h*.93),'Seal')
        for j in range(n):
            m.box((.053,0,h*.9*((j+.5)/n-.5)),(.044,w*.937,h*.42/n),c,rot(.16,'Y'))
def hoist(m,p,span,t,c='Ochre',facing=I):
    with m.at(tr(p)@facing):
        for s in both():
            m.box((0,s*span*.5,0),(t*2.4,t*4,t*4),'Graphite')
        m.tube([(0,-span/2,0),(t*4,-span/2,0),(t*6,-span/2+2*t,0),(t*6,span/2-2*t,0),(t*4,span/2,0),(0,span/2,0)],t,c)
def hardline(m,points,r=.025,c='Rubber',clamp='Nickel',steps=10):
    m.tube(points,r,c,steps)
    for a,b in zip(points,points[1:]):
        v=V(b)-V(a)
        if v.length<r*6: continue
        for t in (.11,.89):
            pos=V(a)+v*t
            m.rod(pos-v.normalized()*r*.63,pos+v.normalized()*r*.63,r*1.29,clamp,steps)
def grill(m,p,r,facing=I,n=12):
    with m.at(tr(p)@facing):
        m.cyl(ZERO,r,.048,'Tar',32)
        m.ring((0,0,.023),r*.89,r,.048,'Nickel',32)
        m.cyl((0,0,.029),r*.18,.05,'Steel',16)
        for a in angles(n):
            with m.at(rot(a)): m.box((r*.51,0,.035),(r*.68,r*.15,.024),'Steel',rot(-.22))
        for j in range(1,5): m.torus((0,0,.064),r*(.1+.166*j),r*.015,'Graphite',32,6)
        for a in angles(4): m.rod(circle(.13*r,a,.075),circle(.94*r,a,.075),.014*r,'Steel',6)

# Low-chroma industrial palette. These values describe the original undercoat.
palette('Ash','8d908a',.47,.59,ice=.61,wear=.94)
palette('RimeMetal','70797b',.68,.46,ice=.72,wear=.92)
palette('Mill','41484d',.63,.47,ice=.45,wear=.94)
palette('Oxide','824d36',.41,.56,ice=.63,wear=1.)
palette('IcePaint','8e9899',.46,.52,ice=.89)
palette('Rescue','92472e',.39,.58,ice=.58)
palette('Orange','a04d33',.41,.52,ice=.44)
palette('Cherry','753321',.55,.49,ice=.31)
palette('Ochre','b37c40',.42,.48,ice=.17)
palette('Nickel','929596',.76,.38)
palette('Graphite','373f45',.54,.47)
palette('Storm','556369',.50,.51)
palette('Alloy','777f82',.61,.36)
palette('Rubber','2c2f30',.01,.81,wear=.72,ice=.21)
palette('Jet','22282c',.44,.43)
palette('Steel','4a5559',.71,.39,wear=.79,ice=.29)
palette('BlueIron','283846',.55,.51,wear=.88,ice=.52)
palette('Sill','747777',.31,.53,wear=.75,ice=.5)
palette('Concrete','626363',.06,.77,wear=.91,ice=.77)
palette('Lichen','51534a',.44,.43,wear=.96,ice=.49)
