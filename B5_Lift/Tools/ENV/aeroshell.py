"""B4: split thermal shell, drive yokes, service keels. All geometry is car-relative.
The pressure hull and the transit clearance through the two arrestors are unchanged.
"""
from flightkit import *
def section(spec,t,offset=0.):
    z,cx,cy,w,d,p=spec
    # Super-ellipse in a square parametrisation. Sampling the usual signed
    # powers of cos/sin would produce enormous gaps on a nearly flat side.
    a=cos(t);b=sin(t)
    r=(abs(a)**p+abs(b)**p)**(-1./p)
    return V((cx+(w+offset)*a*r,cy+(d+offset)*b*r,z))
def between(a,b,t):return [i*(1.-t)+j*t for i,j in zip(a,b)]
def interp(levels,z):
    for a,b in zip(levels,levels[1:]):
        if z<=b[0]:return between(a,b,min(1.,max(0.,(z-a[0])/(b[0]-a[0]))))
    return levels[-1]

def plate(m,profile,low,high,lo,hi,c,raise_by=.043,rim=.031,steps=9,bev=.014):
    # Section swept over a spherically rounded shoulder. Each removable tile
    # has thickness with a folded edge and independent tangent charts.
    left=(hi-lo)*.015
    small=min(.023*abs(high-low),bev)
    levels=[low,low+small]+[l[0] for l in profile if low+small<l[0]<high-small]+[high-small,high]
    arc=[lo]+[lo+left+(hi-lo-2*left)*i/steps for i in range(steps+1)]+[hi]
    verts=[];faces=[];mats=[];uvs=[];shades=[]
    n=len(arc)
    for j,z in enumerate(levels):
        spec=interp(profile,z)
        for k,t in enumerate(arc):
            edge=k in (0,n-1) or j in (0,len(levels)-1)
            verts.append(section(spec,t,raise_by-(rim if edge else 0.)))
            if not j or not k:continue
            i=j*n+k
            faces.append((i-n-1,i-n,i,i-1))
            mats.append(c if not callable(c) else c((arc[k-1]+t)*.5,(levels[j-1]+z)*.5))
            u=t*3.;u0=arc[k-1]*3.
            v=z*.731;v0=levels[j-1]*.731
            uvs.append([(u0,v0),(u,v0),(u,v),(u0,v)])
            shades.append(j not in (1,len(levels)-1) and k not in (1,n-1))
    m.add(verts,faces,mats,uvs,shades)
def vessel(m,profile,body,n=68):
    verts=[];faces=[];idx=[];smooth=[]
    for j,s in enumerate(profile):
        for t in angles(n):
            verts.append(section(s,t))
        if j:
            for i in range(n):
                k=j*n+i;end=j*n+(i+1)%n
                faces.append((k-n,end-n,end,k))
                idx.append(body if isinstance(body,str) else body[j-1])
                smooth.append(True)
    for side in (0,len(profile)-1):
        faces.append(tuple(range(n*side,n*side+n))[::1 if side else -1])
        idx.append('ShaftRib');smooth.append(False)
    m.add(verts,faces,idx,smooth=smooth)
def streak(m,profile,a,b,z0,z1,w,c):
    def pin(z):
        t=a+(b-a)*(z-z0)/(z1-z0)
        return section(interp(profile,z),t,.105)
    heights=[z0]+[s[0] for s in profile if z0<s[0]<z1]+[z1]
    for low,hi in zip(heights,heights[1:]):
        m.rod(pin(low),pin(hi),w,c,8)
    for z in heights[1:-1]:
        m.cyl(pin(z),w*1.35,w*2.7,'CapSeal',9)

def crown(m):
    # Three levels of ablative tiles, plus an exposed fluid return gap. The
    # aft service hatch is offset, to clear the cables in the pressure spine.
    levels=[
       (5.953,-.719,0.,4.207,5.696,6.4),(6.372,-.712,0.,4.385,5.861,5.46),
       (6.749,-.663,0.,4.392,5.813,4.74),(7.21,-.543,0.,4.309,5.673,4.36),
       (7.876,-.511,0.,4.076,5.513,3.942),(8.591,-.482,0.,3.866,5.313,3.51),
       (9.743,-.37,0.,3.547,4.766,3.212),(10.444,-.293,0.,3.27,4.277,2.982),
       (11.33,-.134,0.,2.89,3.601,2.771),(12.132,-.067,0.,2.427,2.753,2.46),
       (12.873,.031,0.,1.82,1.98,2.26),(13.238,.084,0.,1.389,1.491,2.09),
       (13.492,.126,0.,.921,.95,2.),(13.612,.136,0.,.607,.624,2.)]
    vessel(m,levels,'CapSeal',88)
    parts=[0.,.232,.491,.744,1.013,1.355,pi*.5,1.827,2.126,2.342,2.591,2.727,2.949,pi]
    for d in both():
        for k,(q0,q1) in enumerate(zip(parts,parts[1:])):
            for j,(z0,z1) in enumerate([(6.091,6.689),(6.731,7.756),(7.876,9.619),
                               (9.667,11.223),(11.26,12.427),(12.474,13.052),(13.076,13.581)]):
                gap=.0022 if j<4 else .0041
                lo=min(d*q0,d*q1)+gap;hi=max(d*q0,d*q1)-gap
                c='Ceramide' if (k*3+j+(d==1))%5 else 'Chalk'
                if j==0:c='Oxidized'
                elif j==1:c='CowlSteel'
                elif k in (0,5,9):c='BasaltTile' if j<4 else 'CowlSteel'
                if k in (10,11,12) and j in (1,2):c='BasaltTile'
                if j==6:c='CowlSteel'
                if k==7 and j in (2,3):
                    for i in range(9):
                        z=z0+.019+i*(z1-z0)/9.
                        plate(m,levels,z,z+.098,lo,hi,'Oxidized',.105,.046,5)
                else:
                    plate(m,levels,z0,z1,lo,hi,c,.072,.041,6)
                if j==1 and k not in (0,5,12):
                    plate(m,levels,6.932,7.169,lo+.008,hi-.011,'DriveGold' if k in (2,4,8) else 'Oxidized',.086,.009,5)
                if (k+j)%3==1 and 1<j<4:
                    plate(m,levels,z0+.073,z0+.189,lo+.018,lo+.096,'Livery' if k in (3,8,11) else 'CowlSteel',.093,.017,4)
        for i,ang in enumerate((.417,1.37,2.18,2.4,2.851)):
            streak(m,levels,ang*d,(ang-.024)*d,6.377,10.33 if i%2 else 11.824,.047 if i%2 else .032,'CowlSteel')
        # Lower rails across the rear heat shield.
        for i in range(2):
            streak(m,levels,(2.94+.032*i)*d,(2.966+.038*i)*d,6.31,9.42,.054,'Inconel')
        for j in range(5):
            plate(m,levels,6.748,7.653,d*(2.947-.048*j)-.013,d*(2.947-.048*j)+.013,'Duct',.142,.044,4)
    for z,r,h,c in ((13.571,.673,.097,'Iron'),(13.634,.602,.092,'CowlSteel'),(13.701,.47,.181,'CapSeal'),(13.837,.41,.147,'Oxidized')):
        m.cyl((.136,0,z),r,h,c,36)
    m.cyl((.136,0.,13.947),.342,.091,'GripPaint',32)
    for i in range(8):
        t=tau*i/8.
        m.cyl((.136+.497*cos(t),.497*sin(t),13.706),.041,.082,'Titan',10)

def skids(m):
    for d in both():
        # The guide rail is at y=8.438. The two drive housings straddle the
        # existing four animated clamps and clear the transfer receiver.
        for back in both():
            x=-.52+back*3.871
            y=d*5.62
            levels=[
            (-4.718,x-back*.411,y-d*1.263,.307,.451,2.2),
            (-4.186,x-back*.29,y-d*.918,.556,.827,2.74),
            (-3.052,x-back*.186,y-d*.561,.981,1.234,3.17),
            (-1.513,x,y,1.162,1.409,3.79),(-.862,x+.103*back,y+.114*d,1.095,1.367,4.53),
            (1.449,x+.169*back,y+.252*d,1.013,1.332,3.91),(4.893,x+.124*back,y+.113*d,1.061,1.307,3.94),
            (5.918,x+.053*back,y,1.091,1.329,3.774),(6.616,x,y-d*.06,1.09,1.229,3.481),
            (7.822,x-.164*back,y-d*.214,1.016,1.183,3.373),(8.776,x-.431*back,y-d*.642,.936,1.091,3.21),
            (9.889,x-.866*back,y-d*1.107,.861,.929,2.712),
            (10.37,x-1.154*back,y-d*1.414,.636,.632,2.521),
            (10.646,x-1.327*back,y-d*1.59,.321,.307,2.18)]
            vessel(m,levels,'CapSeal',41)
            for i,t in enumerate(angles(10,pi*.1)):
                for j,(low,hi) in enumerate([(-4.671,-3.718),(-3.671,-1.861),(-1.776,-.982),(-.799,1.23),
                                              (1.29,4.13),(4.188,5.656),(5.876,6.19),(6.25,8.38),(8.46,9.785),(9.822,10.638)]):
                    if i in (2,7) and j in (3,4,5):continue
                    if j in (0,2,6):c='Oxidized'
                    elif j in (3,4,5):c='BasaltTile' if i%3 else 'CowlSteel'
                    elif j==7:c='CowlSteel' if i%2==0 else 'BasaltTile'
                    elif j==8:c='Chalk'
                    else:c='Ceramide' if i%2 else 'CowlSteel'
                    plate(m,levels,low,hi,t-.303,t+.303,c,.055,.041,4)
                    if j==5:plate(m,levels,5.08,5.279,t-.296,t+.296,'Livery',.076,.011,3)
                    if j==1:plate(m,levels,-2.251,-2.053,t-.296,t+.296,'DriveGold',.074,.013,3)
            for s in both():
                for j in range(3):
                    th=(pi*.5+(j-1)*.138)*s
                    streak(m,levels,th,th-.104*s,-1.561,6.66,.053,'Duct' if j else 'Inconel')
            for z in (-1.781,-.871,2.763,5.741,8.43):
                plate(m,levels,z-.045,z+.051,0.,tau,'Titan',.144,.063,49)
            for z in (-1.322,5.961,8.112):
                t=pi*.5*d+.241*back
                plate(m,levels,z-.071,z+.082,t-.35,t+.35,'CapSeal',.192,.06,8)
                plate(m,levels,z-.031,z+.032,t-.264,t+.264,'Sodium' if z<6. else 'AlpineArc',.197,.003,7)
            # Parallel deployable cooler ribs, with recessed service splices.
            angle=0. if back>0 else pi
            for j in range(14):
                z=1.44+j*.181
                plate(m,levels,z,z+.136,angle-.471,angle+.471,'CapSeal',.127,.027,6)
                plate(m,levels,z+.026,z+.098,angle-.429,angle+.429,'CowlSteel',.181,.031,5)
            for j in range(4):
                z=6.671+.316*j
                plate(m,levels,z,z+.196,angle-.422,angle+.422,'CapSeal',.134,.034,5)
            # Bellows at the drive end.
            cx,cy=levels[0][1:3]
            m.cyl((cx,cy,-4.651),.371,.361,'Oxidized',22,r2=.311)
            m.cyl((cx,cy,-4.81),.314,.149,'Iron',20,r2=.271)
            m.ring((cx,cy,-4.904),.253,.361,.134,'Duct',24)
            m.ring((cx,cy,-4.929),.181,.221,.078,'Sodium',21)

def vehicle(a):
    for k,c,me,r in [
        ('Chalk','abafa9',.148,.58),('Ceramide','818988',.227,.544),
        ('Oxidized','505052',.416,.532),('BasaltTile','24282d',.126,.728),
        ('CowlSteel','5b605f',.636,.435),('DriveGold','b96a30',.314,.615),
        ('Livery','7d3225',.271,.526)]:
        palette(k,c,me,r,ice=0.,wear=.97)
    # SEV-02 carries its own frame and roof. Retain the five true sight ports.
    sightline(a)

def traction(a):
    # The central low pressure dome sits between two independent traction
    # cassettes. The upper / lower banks line up with the actual moving shoes.
    # Build in local Y toward the cable, rotate the second one as a unit.
    m=Mesh()
    for d in both():
        with m.at(tf((-.514,0.,0.),rz=pi if d<0 else 0.)):
            for x in (-1.98,1.98):
                s=1 if x>0 else -1
                # Main channel rails, tapered at the lower stop. The cable
                # slot at (0,8.438) stays open throughout the lift.
                m.chamfer((x,7.244,5.199),(.671,.833,16.923),.13,'BasaltTile')
                m.chamfer((x+.308*s,7.246,5.389),(.17,.754,16.622),.081,'CowlSteel')
                m.box((x+.361*s,7.209,4.685),(.091,.313,15.074),'CapSeal')
                for k in range(5):
                    z=-2.32+k*3.349
                    m.chamfer((x+.41*s,7.217,z),(.126,.64,2.912),.059,'Oxidized')
                    m.box((x+.48*s,7.212,z),(.037,.346,2.312),'CowlSteel')
                    m.box((x+.401*s,7.249,z+1.579),(.171,.724,.177),'Inconel')
                    for i in both():
                        m.cyl((x+.512*s,7.222,z+1.274*i),.071,.114,'Iron',7,'X')
                for j in (-1,1):
                    y=6.731 if j<0 else 7.714
                    m.cyl((x-.104*s,y,5.36),.094,16.391,'Duct',12)
                    m.cyl((x+.131*s,y,5.36),.108,16.189,'Inconel' if j>0 else 'Iron',12)
                    for k in range(10):
                        z=-2.111+k*1.613
                        m.box((x,y,z),(.583,.34,.14),'ShaftRib')
                        m.cyl((x+.14*s,y,z+.131),.137,.134,'CowlSteel',9)
                m.beam((x,7.23,-2.6),(s*1.41,7.84,-4.6),.54,.81,'CowlSteel')
                m.beam((x,7.07,-2.566),(s*2.887,4.357,-3.407),.74,.91,'Iron')
                # Two high banks of greased rollers. The partial metal guards
                # face the occupied cabin. Expose the hub on the outside.
                for k,z in enumerate((-3.33,-1.72,7.366,9.048,12.117,13.826)):
                    y=8.241
                    m.chamfer((x,y,z),(.812,1.73,1.414),.179,'Iron')
                    m.box((x,7.837,z+.527),(1.267,1.119,.177),'CowlSteel')
                    for extra,r,depth,col in [(-.515,.662,.573,'CapSeal'),(-.21,.684,.134,'Oxidized'),
                                (.411,.642,.12,'Chalk'),(.483,.516,.102,'Iron'),(.574,.433,.16,'CowlSteel'),
                                (.651,.297,.138,'Inconel'),(.724,.209,.139,'ShaftRib'),(.809,.131,.041,'Oxidized')]:
                        m.cyl((x+s*extra,y,z),r,depth,col,27,'X')
                    for phi in angles(9):
                        m.cyl((x+s*.546,y+cos(phi)*.58,z+sin(phi)*.58),.042,.093,'Iron',7,'X')
                    m.beam((x+s*.68,y,z),(x+s*.501,7.231,z+.638),.093,.239,'Oxidized')
                    m.box((x,9.139,z),(.894,.21,.46),'CapSeal')
                    m.box((x,9.247,z),(.548,.091,.171),'Warning' if k in (0,5) else 'GripPaint')
                # Recessed amber work face and armoured spine with a painted
                # chevron across the two uppermost cassettes.
                for level in (1.921,10.584):
                    m.chamfer((x,8.472,level),(.984,1.692,1.373),.094,'Oxidized')
                    m.box((x+.527*s,8.46,level),(.104,1.484,1.119),'BasaltTile')
                    for k in range(6):
                        m.box((x+.624*s,8.451,level+.137*(k-2.5)),(.161,1.281,.091),'CowlSteel',rot(.18,'Y'))
                    m.box((x+.613*s,8.44,level+.581),(.11,1.29,.137),'DriveGold')
                    m.box((x+.623*s,8.44,level-.572),(.107,.972,.056),'Sodium')
                # Sloping load paths from the overhead beam to the rail pods.
                for off,rad,col in ((0.,.314,'Oxidized'),(-.363,.098,'Inconel'),(.47,.091,'Duct')):
                    m.rod((s*(1.647+off),6.998,12.731),(s*(1.647+off),2.478,9.852),rad,col,14)
                    m.rod((s*(1.647+off),6.978,8.724),(s*(1.647+off),3.594,10.698),rad*.78,col,12)
                m.beam((x,7.014,12.342),(x,2.498,10.226),.618,.684,'BasaltTile')
                m.beam((x+.309*s,7.007,12.329),(x+.309*s,2.518,10.225),.088,.517,'CowlSteel')
                m.beam((x+.364*s,6.91,12.251),(x+.364*s,3.536,10.686),.083,.117,'DriveGold')
                m.beam((x+.109*s,6.879,8.116),(x+.105*s,3.813,10.677),.281,.353,'Oxidized')
                for j in range(6):
                    y=3.22+j*.645
                    z=10.63+j*.299
                    m.cyl((x+.407*s,y,z),.119,.141,'Iron',12,'X')
                    m.cyl((x+.498*s,y,z),.061,.083,'Titan',6,'X')
                    if j>1:
                        m.rod((x+.42*s,y,z+.091),(x+.42*s,y+.272,z+.231),.031,'AlpineArc',9)
                for k in range(3):
                    x1=x+s*(.173+k*.147)
                    cable(m,[(x1,6.812,9.47),(x1,5.84,8.88),(x1+s*.816,4.81,8.413),
                                 (x1+s*.773,4.593,7.77),(x1+s*1.23,4.793,6.713)],.063,'Recess','Titan',4,8)
                # Magnet cartridge heads taper into the incoming guide.
                m.chamfer((x,8.04,14.967),(1.123,2.137,.714),.186,'CowlSteel')
                m.chamfer((x,8.02,15.37),(.931,1.856,.279),.153,'BasaltTile')
                m.chamfer((x,8.031,15.556),(.664,1.337,.162),.141,'Oxidized')
                m.box((x+s*.585,7.926,14.969),(.091,1.678,.239),'BasaltTile')
                for j in both():m.box((x+s*.633,7.917+.39*j,14.967),(.053,.611,.093),'AlpineArc')
                for k in range(2):
                    m.cyl((x,7.667+.728*k,15.83),.137,.511,'Titan',14)
                    m.cyl((x,7.667+.728*k,16.111),.116,.12,'StopLight',13)
                for z in (6.45,11.617,14.267):
                    m.rod((x,6.733,z),(x-.66*s,7.933,z),.151,'Oxidized',10)
            # The span is kept inboard of the moving cable itself.
            for z in (-1.937,7.117,11.976,14.798):
                m.chamfer((0.,7.12,z),(4.047,.91,.698),.186,'ShaftRib')
                m.box((0.,6.63,z),(3.647,.217,.467),'CowlSteel')
                m.box((0.,6.49,z),(2.517,.081,.147),'CapSeal')
                for j in both():
                    m.box((1.063*j,6.446,z),(.611,.051,.093),'Sodium')
                    m.beam((0.,6.94,z),(1.861*j,7.133,z-1.117),.311,.28,'CowlSteel')
            # Braced spine at each corner of the boarding opening. A broad
            # pair of forged members, asymmetrical bundles, no clipping into
            # the jetway or the pressure seats.
            for z in (-.526,5.731):
                m.beam((-4.5,5.421,z),(-2.102,7.184,z+.731),.543,.487,'CowlSteel')
                m.rod((-4.6,5.812,z+.271),(-2.33,7.467,z+.988),.132,'Inconel',12)
    for k in both():
        m.beam((k*1.646-.514,-3.791,10.797),(k*1.646-.514,3.791,10.797),.623,.714,'Oxidized')
        for j in (-1,1):
            x=k*(1.246+.304*j)-.514
            m.cyl((x,0.,11.114),.131,7.11,'Duct',12,'Y')
            for i in range(7):
                m.cyl((x,i*1.11-3.33,11.11),.169,.14,'Iron',11,'Y')
        for i in (-1,1):
            m.chamfer((k*1.64-.514,2.149*i,11.233),(.958,.847,.728),.113,'CowlSteel')
            m.box((k*1.64-.514,2.149*i,11.602),(.597,.471,.065),'BasaltTile')
            m.box((k*1.64-.514,2.149*i,11.658),(.424,.077,.046),'Sodium')
    for y in (-2.94,0.,2.94):
        m.chamfer((-.514,y,10.569),(3.44,.664,.59),.15,'Iron')
    a.one('TractionBridge',m,bevel=.009,segments=1,collide=False)

def sightline(a):
    # The upper third of the original panoramic pane is now the service
    # void above five pressure windows. Build the actual weather side here,
    # on the outward face of the glass. Keep clear of the player's sightline.
    from pressure_wall import window_ring
    from passengerkit import decal
    m=Mesh()
    cap(m,(2.931,0.,3.526),(.161,9.931,2.042),'CapSeal',.174)
    cap(m,(3.128,0.,3.519),(.343,9.821,1.936),'Petrol',.193)
    for sign in both():
        for j in range(4):
            y=sign*(.584+1.173*j)
            c='Ceramide' if j in (0,1) else 'CowlSteel'
            cap(m,(3.284,y,3.557),(.319,1.148,1.812),'Iron',.119)
            cap(m,(3.464,y,3.567),(.187,1.126,1.724),c,.121)
            cap(m,(3.539,y,3.821),(.051,1.024,1.017),'RoofSeal' if j!=2 else 'BasaltTile',.057)
            cap(m,(3.568,y,3.822),(.036,.971,.949),'Ceramide' if j==0 else 'CowlSteel',.061)
            for d in both():
                for t in both():
                    sockethead(m,(3.598,y+d*.419,3.816+t*.392),.019,'Inconel','X',1)
                    m.box((3.594,y+d*.458,3.81+t*.241),(.042,.013,.141),'Iron')
            if j==1:
                cap(m,(3.593,y,3.814),(.041,.733,.793),'ShaftRib',.071)
                for k in range(7):
                    m.box((3.656,y,3.521+.091*k),(.126,.71,.039),'CowlSteel',rot(.37,'Y'))
            if j==2:
                cap(m,(3.615,y,3.924),(.081,.697,.489),'Petrol',.081)
                for d in both():
                    m.cyl((3.66,y+.159*d,3.917),.128,.129,'Titan',20,'X')
                    m.cyl((3.727,y+.159*d,3.917),.109,.044,'Recess',20,'X')
                    m.cyl((3.748,y+.159*d,3.917),.077,.041,'BlackGlass',20,'X')
            if j==3:
                for k in range(3):
                    cap(m,(3.596,y,3.561+.257*k),(.08,.717,.159),'Iron' if k!=2 else 'TankCoat',.031)
                    m.box((3.647,y,3.565+.257*k),(.061,.618,.039),'WhiteTube' if k==2 else 'Livery')
            for z,dz,mat in ((3.151,.176,'BasaltTile'),(2.953,.046,'Chalk'),(2.841,.104,'Livery' if j<3 else 'DriveGold')):
                cap(m,(3.568,y,z),(.037,1.109,dz),mat,.015)
            for d in both():
                cap(m,(3.589,y+d*.317,3.131),(.047,.113,.081),'CowlSteel',.016)
                m.box((3.619,y+d*.317,3.133),(.017,.074,.029),'TankCoat')
        cap(m,(3.617,.586*sign,3.839),(.074,.866,.276),'Petrol',.018)
        decal(m,27 if sign<0 else 0,(3.658,.586*sign,3.839),.843,'X',-1)
        for j in range(4):
            y=sign*(.557+1.131*j)
            m.cyl((3.416,y,2.589),.096,1.062,'CapSeal',18,'Y')
            for d in both():
                m.cyl((3.425,y+.42*d,2.589),.118,.121,'CowlSteel',18,'Y')
        for i in range(5):
            y=(i+.5)*.831*sign
            cap(m,(3.543,y,.524),(.184,.793,.209),'Iron',.041)
            m.box((3.647,y,.519),(.063,.601,.037),'Etched')
    # Four stepped layers roll into each pressure port. The clear aperture
    # is oversized on the outside for oblique views through the inner gasket.
    for i,(y,w) in enumerate(((-4.17,1.19),(-2.371,1.504),(.123,2.278),(2.538,1.513),(4.349,1.129))):
        h=1.546 if i==2 else 1.372
        r=.237 if i==2 else .197
        window_ring(m,2.872,y,1.572,w,h,r,[
            (-.026,.027,'CapSeal'),(.041,.039,'Recess'),(.056,.047,'NickelScrew'),
            (.061,.05,'Iron'),(.119,.095,'TankCoat'),(.128,.103,'CowlSteel'),
            (.114,.119,'Iron'),(.137,.126,'Titan'),(.143,.141,'CowlSteel'),
            (.132,.161,'Petrol'),(.042,.182,'ShaftRib'),(-.043,.173,'Iron')],8)
        for s in both():
            for j in range(6):
                z=(j-2.5)*.182+1.572
                sockethead(m,(3.021,y+s*(w*.5+.132),z),.014,'Inconel','X',1)
            for j in range(7):
                v=y+(j-3)*(w-2*r)/6.
                sockethead(m,(3.021,v,1.572+s*(h*.5+.132)),.014,'Inconel','X',1)
    for y in (-3.37,-1.291,1.708,3.54):
        cap(m,(2.971,y,1.522),(.233,.187,1.714),'Iron',.061)
        m.box((3.097,y,1.698),(.043,.108,1.017),'ShaftRib')
        m.box((3.119,y,1.477),(.036,.044,.091),'DriveGold')
        for z in (1.088,1.982):m.box((3.121,y,z),(.049,.016,.169),'TankCoat')
    a.one('WeatherSide',m,bevel=.007,segments=1,collide=False)
