"""Wind-packed snow adhering to rolling wheels and exposed pressings. In metres."""
from surface import *
palette('StudRubber','22252a',.0,.708,shader='Casing',maps={'Field':'T_SH_Field.png','Fronds':'T_ICE_Rime_Mask.png','Chalk':'T_PH_Powder_Color.jpg','IceNormal':'T_PH_Powder_Grain.jpg','RubberGrain':'T_PH_Grit_Grain.jpg','WearMap':'T_SH_Wear.png'},scalar={'SaltLoad':.637})
palette('Salt','89939d',.026,.723,ice=.91,wear=.746)
palette('DirtyPowder','5b6870',.11,.733,ice=.791,wear=.829)
palette('PackedSlush','434d54',.057,.531,ice=.596,wear=.964)
palette('Sinter','a3afbd',.016,.827,ice=.994,wear=.662)
palette('Winterized','8f8472',.324,.518,ice=.497,wear=.906)
def clump(m,p,scale,c,rng,n=9):
    # Closed irregular clods with buried roots. Unwelded from the parent metal.
    pts=[(0,0,-.741*scale[2])]
    faces=[]
    for i,(r,z) in enumerate(((.66,-.34),(1.,.13),(.611,.761))):
        for j in range(n):
            phi=tau*(j+.213*(i%2)+rng.uniform(-.166,.166))/n
            radius=r*rng.uniform(.819,1.248)
            pts.append((scale[0]*cos(phi)*radius,scale[1]*sin(phi)*radius,scale[2]*(z+rng.uniform(-.173,.174))))
    pts.append((.12*scale[0],.13*scale[1],scale[2]))
    for j in range(n):
        k=(j+1)%n
        faces.append((0,k+1,j+1))
        for start in (1,n+1):faces.append((start+j,start+k,start+k+n,start+j+n))
        faces.append((2*n+1+j,2*n+1+k,3*n+1))
    with m.at(tr(p)):m.add(pts,faces,c,smooth=True)
def spindrift(m,side,salt=7117):
    # A connected, ragged ribbon, buried below the sidewall where a patch ends.
    rng=random.Random(salt+213*side)
    n=264
    with m.at(rot(pi if side<0 else 0.,'X')):
        p=[];f=[];ids=[];uv=[]
        rings=[(.662,.537),(.697,.569),(.726,.55),(.764,.552),(.792,.563),(.852,.563),(.919,.574),(.986,.577),(1.031,.575),(1.082,.575),(1.119,.567),(1.145,.548),(1.181,.518),(1.202,.499),(1.221,.478),(1.243,.436),(1.242,.343)]
        count=len(rings)
        for j in range(n):
            a=tau*j/n
            for i,(r,l) in enumerate(rings):
                strain=.174*sin(5*a+.174*i*side)+.213*cos(11*a+.684*side)+.118*sin(32*a+.41*i)
                breakage=rng.uniform(-.148,.179)+.061*sin(a*77.-.94*i)
                deposit=.396+strain+breakage+.138*cos(i*.66)+.161*(i>10)-.239*(i in (4,5,6))
                bulge=max(-.026,min(.061,(deposit-.481)*.119))
                if i==0 or i==count-1:bulge=-.036
                x=(i/(count-1.))**3
                p.append(circle(r+rng.uniform(-.007,.007)+bulge*x,a+rng.uniform(-.004,.004),l+bulge*(1.-x)))
        for j in range(n):
            for i in range(count-1):
                k=j*count+i;b=((j+1)%n)*count+i
                f.append((k,k+1,b+1,b))
                ids.append('Salt' if i in (1,2,9,10,11,12) else 'DirtyPowder')
                u=j/n*6.;v=i*.031
                uv.append([(u,v),(u,v+.031),(u+6./n,v+.031),(u+6./n,v)])
        m.add(p,f,ids,uv,True)
        for j,a in enumerate(angles(44)):
            with m.at(rot(a+.011*side)):
                if rng.random()<.794:
                    clump(m,(1.176,-.044,.549),(.039,.054,.043*rng.uniform(.63,1.14)),'DirtyPowder' if j%5 else 'Salt',rng,6)
                if rng.random()<.609:
                    clump(m,(1.258,-.022,.281),(.026,.062,.147),'DirtyPowder' if j%6 else 'PackedSlush',rng,7)
                if rng.random()<.36:
                    clump(m,(.537,-.006,.499),(.043,.061,.036),'PackedSlush',rng,6)
                if j%2:
                    m.box((.823,.006,.572),(.019,.071,.009),'Rubber',rot(.23))
def lip(m,p,size,rng,colour='Salt'):
    x,y,z=p
    length,width,depth=size
    n=max(3,int(length/.193))
    for i in range(n):
        if rng.random()<.12:continue
        X=x+((i+.5)/n-.5)*length
        scale=rng.uniform(.38,1.)
        clump(m,(X,y+rng.uniform(-.12,.12)*width,z),(.761*length/n,width*scale,depth*scale),colour if i%4 else 'DirtyPowder',rng,8)
