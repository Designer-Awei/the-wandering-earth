"""Space hardware common to the airlock and station. No ground weathering."""
from surface import *
from mathutils import noise
palette('FrostWhite','c2c2b9',.22,.39,ice=0.,wear=.213)
palette('Invar','707373',.76,.271,ice=0.,wear=.31)
palette('Heatpipe','aaa69d',.79,.291,ice=0.,wear=.361)
palette('Tungsten','292b2c',.611,.34,ice=0.,wear=.43)
palette('Baffle','141920',.484,.571,ice=0.,wear=.273)
palette('Binder','bb6729',.42,.447,ice=0.,wear=.317)
palette('Strap','564f46',.24,.535,ice=0.,wear=.27)
palette('Flax','958e7d',.18,.451,ice=0.,wear=.19)
palette('Copper','ab642c',.68,.291,ice=0.,wear=.34)
palette('Cells','304567',.554,.19,shader='Cells',maps={'Artwork':'T_ORB_Cells.png'})
for key,tint,metal,rough in [('Kapton',(.773,.318,.055),.731,.313),('Beta',(.688,.68,.64),.167,.53),('Mylar',(.253,.289,.329),.902,.26)]:
    palette(key,{'Kapton':'dd933a','Beta':'c6c6c2','Mylar':'7e8896'}[key],metal,rough,shader='Shield',maps={'Field':'T_SH_Field.png'},vector={'Tint':tint},scalar={'Metal':metal,'Slope':rough})
def cushion(m,center,right,up,bend=.071,col='Beta',nx=17,ny=13,seed=0):
    p=V(center);v=V(right);w=V(up); normal=v.cross(w).normalized()
    pts=[];uvs=[];faces=[];nc=[]
    for j in range(ny+1):
        t=j/ny
        for i in range(nx+1):
            u=i/nx
            k=V((8*u,7*t,seed*.4713))
            fold=noise.fractal(k*.71,.87,2.043,4)
            tuck=(abs(sin(pi*t)*sin(pi*u)))**.317
            grain=(1-abs(noise.noise(k*1.673)))**3
            h=bend*(.067+tuck*(.681+fold*.482+grain*.348)+sin(38.*u+4.*fold)*.091)
            pts.append(p+(u-.5)*v+(t-.5)*w+normal*h)
            if i==nx or j==ny:continue
            k0=i+j*(nx+1)
            faces.append((k0,k0+1,k0+nx+2,k0+nx+1))
            uvs.append([(u,t),(u+1/nx,t),(u+1/nx,t+1/ny),(u,t+1/ny)])
    m.add(pts,faces,col,uvs,smooth=True)
    for sign in both():
        m.rod(p-.5*v+sign*.5*w,p+.5*v+sign*.5*w,bend*.136,'Strap',7)
        m.rod(p-.5*w+sign*.5*v,p+.5*w+sign*.5*v,bend*.136,'Invar',7)
def spar(m,p,q,d=.097,material='FrostWhite',wrap='Invar',n=12):
    # Orthogonal tube with visible swaged ends and bolted ring couplings.
    dist=(V(q)-V(p)).length
    with m.at(align_z(p,q)):
        m.cyl(ZERO,d,dist,material,n)
        for sign in both():
            h=dist/2.
            m.cyl((0,0,sign*(h-1.69*d)),d*1.16,d*2.729,wrap,n)
            m.cyl((0,0,sign*(h-2.413*d)),d*1.28,d*.43,'Tungsten',n)
            m.cyl((0,0,sign*(h-.961*d)),d*1.288,d*.563,'Heatpipe',n)
def segments(m,pts,d,c,wrap='Invar',n=8):
    for p,q in zip(pts,pts[1:]):m.rod(p,q,d,c,n)
    for i,p in enumerate(pts[:-1]):
        if i%9: continue
        v=(V(pts[i+1])-V(p)).normalized()*(1.411*d)
        m.rod(V(p)-v,V(p)+v,d*1.15,wrap,n)
def pallet(m,p,r=.5):
    with m.at(tr(p)):
        m.box(ZERO,(1.83*r,1.261*r,1.68*r),'Invar')
        m.box((.919*r,0,0),(.067*r,1.217*r,1.579*r),'Tungsten')
        for s in both():
            m.box((.984*r,.519*s*r,0),(.118*r,.086*r,1.612*r),'FrostWhite')
            for z in (-.687,-.58,.582,.685):m.cyl((1.043*r,.51*s*r,z*r),.032*r,.078*r,'Tungsten',8,'X')
        for i in range(4):
            m.box((.991*r,0,(i-1.5)*.358*r),(.109*r,.824*r,.312*r),'Heatpipe')
            for j in range(3):m.box((1.055*r,-.32*r,(i-1.5)*.358*r+(j-1)*.049*r),(.021*r,.103*r,.026*r),'Tungsten')
            m.box((1.061*r,.263*r,(i-1.5)*.358*r),(.021*r,.203*r,.071*r),'BlueIron')
        m.cyl((-.366*r,.284*r,.949*r),.186*r,.24*r,'Baffle',12)
        m.cyl((-.366*r,.284*r,1.099*r),.126*r,.147*r,'FrostWhite',12)
        for j in range(8):
            m.box((-.839*r+j*.211*r,0,-.911*r),(.059*r,1.187*r,.19*r),'Tungsten')
