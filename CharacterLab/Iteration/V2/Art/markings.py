"""Bind-space seams and recessed registration plates for the EVA suit.
All coordinates are authored against the original mesh UV0. No extra meshes.
"""
from glbread import *
from pressure import sm,sat,rounded,band,raster
tau=2*np.float32(np.pi)
def overlay(img,cov,col):
    img+=(np.array(col,dtype='f')-img)*cov[...,None]
def armfields(src,N):
    pr=next(src.prim('material_2'));P=pr['POSITION'];tri=pr['indices'];UV=pr['TEXCOORD_0']
    # Both arms are uniquely unwrapped. Treat them independently in their bind-pose space.
    L=abs(P[:,0]);axes=(P[:,1]>166)&(L>28)&(L<94.5)
    tri=tri[axes[tri].all(1)]
    idx,t=raster(UV,tri,P,N)
    x=abs(t[:,0]);Y=t[:,1]-190.1;Z=t[:,2]+10.31-.04*(66-x)
    a=np.arctan2(Y,Z);diam=np.hypot(Y,Z)
    # Upper arm textile trim, restrained two-colour weave, two rows of cream topstitching.
    q=x+.41*np.sin(a+.27)+.23*np.sin(a*2.0+1.27)-41.55
    top=band(q,0,2.54,.18)
    fold=band(abs(q),2.44,.11,.103)
    piping=band(q,-1.48,.54,.175)*(.64+.36*sm(-.23,.08,np.sin(a+.68)))
    thread=band(abs(q),2.08,.084,.096)*sm(-.31,.23,np.cos(a*94+.13))
    # A second double-lap closure near the forearm, then a small folded zipper guard.
    e=x+.23*np.cos(a*2.0-.05)+.23*np.cos(a*3.0)-86.75
    c=band(e,0,2.70,.172)
    sides=band(abs(e),2.53,.094,.084)
    dashes=band(abs(e),2.12,.086,.092)*sm(-.18,.28,np.cos(a*77+.3))
    knurl=sm(-.44,.65,np.cos(9.3*e))*c
    sealfold=band(e,.93,.46,.13)*c
    # A stitched lengthwise panel joins wrist and upper arm instead of a cut-off UV line.
    s=(a-.52+.051*np.sin(x*.17))*diam
    guide=sm(-2.6,-3.0,q)*sm(31.9,34.8,x)+sm(2.25,3.02,q)*sm(-2.43,-2.85,e)
    guide=sat(guide)
    strip=band(s,0,.85,.13)*guide
    pair=band(abs(s),.68,.10,.12)*guide
    stitch=band(abs(s),.34,.084,.091)*sm(-.36,.24,np.cos(x*9.03))*guide
    # Three short registration ticks are woven into each outer bicep band.
    ticks=band(a,1.46,.43,.024)*band(q,.77,.69,.13)*sm(-.38,.22,np.cos((a-1.46)*tau*3.33+.34*q))
    wear=sm(1.8,.1,np.minimum(abs(abs(q)-2.37),abs(abs(e)-2.60)))
    alltrim=np.maximum(top,c)
    thread=np.maximum.reduce([thread,dashes,stitch])
    h=.26*alltrim+.13*strip+.16*thread-.32*(pair+fold+sides)+.065*knurl+.12*sealfold
    cover=np.maximum.reduce([strip,c,top,wear])
    d=np.column_stack([top,c,fold+sides,piping,thread,sealfold,strip,pair,ticks,h,wear]).astype('f')
    good=cover>1e-4
    pix=idx[good];print('EVA arm inlays',len(pix),flush=True)
    # 4-pixel guard at open chart edges. No periodic wrap to a neighbouring part.
    tmp=np.ones((N,N),np.uint8)*255;tmp.ravel()[pix]=0
    dist,lab=cv.distanceTransformWithLabels(tmp,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
    ext=np.flatnonzero((dist<=4.25).ravel()).astype(np.int32)
    out=d[good][lab.ravel()[ext]-1]
    out[dist.ravel()[ext]>1.5,:]*=.59
    return ext,out
def armfinish(fields,start,end,N,rgb,rough,metal,ao,h,dm,grain_l,grain):
    pix,V=fields
    u,v=np.searchsorted(pix,[start*N,end*N]);i=np.unravel_index(pix[u:v]-start*N,ao.shape)
    if v==u:return
    top,c,edge,stripe,thread,seal,strip,pair,ticks,lift,dirt=V[u:v].T
    m=rgb[i].copy();base=grain_l[i];noise=grain[i]
    overlay(m,.60*top,[144,149,145]);overlay(m,.62*c,[165,167,163])
    overlay(m,.27*strip,[172,169,153])
    overlay(m,.40*(pair+edge),[84,83,75])
    overlay(m,.93*stripe,[156,56,35]);overlay(m,.65*seal,[102,119,124])
    overlay(m,.72*ticks,[65,74,76]);overlay(m,.85*thread,[225,217,194])
    m+=((base*4+noise*1.5-5.5)*dirt)[:,None];rgb[i]=m
    h[i]+=lift;rough[i]+=(.025*base-.07)*(top+c)-.11*stripe
    ao[i]*=1-.09*(pair+edge)
def insignia(x,y,aa):
    # Compact industrial 03. The two glyphs share their cap height and stroke weight.
    def fill(d):return sm(aa,-aa,d)
    zero=rounded(x+.354,y,.302,.50,.151)
    z=fill(zero)*(1-fill(zero+.143))
    cx=x-.354
    t=rounded(cx,y+.209,.292,.289,.127)
    b=rounded(cx,y-.216,.292,.282,.134)
    three=np.maximum(fill(t)*(1-fill(t+.14)),fill(b)*(1-fill(b+.14)))
    cut=sm(-.083,-.166,cx)*sm(.406,.334,abs(y))*sm(.007,.058,abs(y))
    three*=1-cut
    three*=sm(-.179,-.135,cx)+sm(.322,.413,abs(y))*sm(-.135,-.179,cx)
    # Centre bridge between both bowls, tapered to keep the counters distinct.
    bridge=fill(rounded(cx-.014,y,.185,.069,.023))
    return sat(z+np.maximum(three,bridge))
def equip(start,end,N,rgb,rough,metal,ao,h,dm,grain_l,grain,smear,pit):
    # Each patch is confined to a verified unmirrored flat area of the equipment atlas.
    def region(x0,y0,w,h0):
        d=N/1024
        x1=max(0,int((x0-w*.6)*d));x2=min(N,int((x0+w*.6)*d)+2)
        y1=max(start,int((y0-h0*.6)*d));y2=min(end,int((y0+h0*.6)*d)+2)
        if y2<=y1:return None
        xy=np.s_[y1-start:y2-start,x1:x2]
        u=(np.arange(x1,x2,dtype='f')[None,:]+.5)/d-x0
        v=(np.arange(y1,y2,dtype='f')[:,None]+.5)/d-y0
        return xy,u,v
    for xx,yy,w,H,chest in [(32.1,223.1,29.4,34.9,True),(168.0,803.6,57.2,48.4,False)]:
        reg=region(xx,yy,w,H)
        if not reg:continue
        r,u,v=reg
        if chest:u,v=-u,-v
        U=u/w;V=v/H
        d=rounded(u,v,w*.50,H*.50,1.35 if chest else 3.84)
        aa=.176
        frame=sm(aa,-aa,d);border=band(d,-.57,.29,.17);pin=band(d,-1.30,.135,.181)
        substrate=sm(-1.49,-1.84,d)
        wear=sat(.21*smear[r]+.58*pit[r]+.20*sm(.92,1.86,grain_l[r]))
        label=insignia(u/(w*.48 if chest else w*.468),(v+H*.015)/(w*.48 if chest else w*.468),.011)
        label*=1-.73*wear
        panel=rgb[r]; overlay(panel,frame*.79,[75,77,77])
        overlay(panel,border,[152,156,151]);overlay(panel,pin*.64,[38,43,44])
        base=[45,53,55] if chest else [61,69,68]
        overlay(panel,substrate*.92,base)
        # Recessed registration dashes and a baked red datum beneath the index.
        indicator=sm(.16,-.16,rounded(u+w*.207,v-H*.293,w*.129,H*.028,.23))
        ticks=band(V,.293,.021,.006)*band(U,.156,.181,.008)*sm(-.42,.03,np.cos(U*56))
        if chest:
            marks=band(V,-.309,.025,.008)*band(U,.008,.26,.013)*sm(-.35,.18,np.sin(U*87))
        else:
            marks=band(V,-.343,.014,.005)*band(U,.002,.291,.008)
        overlay(panel,indicator*(1-wear),[193,65,33])
        overlay(panel,(ticks*.61+marks*.56)*(1-wear),[183,191,183])
        overlay(panel,label,[218,220,207])
        # Actual crossed fastener grooves are normal relief, with no text or extra geometry.
        screwR=.62 if chest else 1.46
        su=abs(u)-w*.379;sv=abs(v)-H*.394;radius=np.hypot(su,sv)
        socket=sm(screwR+.21,screwR-.06,radius)
        slot=band(su-.47*sv,0,screwR*.11,.091)*socket
        overlay(panel,socket,[113,118,114]);overlay(panel,slot*.85,[31,35,33])
        panel+=((4.4*grain_l[r]+1.76*grain[r]+wear*10)*frame)[...,None]
        h[r]+=.49*frame-.26*pin+.14*border+.064*label+.18*socket-.31*slot
        rough[r]=rough[r]*(1-frame)+frame*(.432+wear*.11+.04*label-.113*socket)
        metal[r]=metal[r]*(1-frame)+frame*(.16+.43*border+.34*socket-.137*label)
        ao[r]*=1-.11*pin-.13*slot
        dm[r]*=1-frame*.94
    # Recessed maroon retroreflector on the back. Microprisms sit behind the protective layer.
    reg=region(170.5,728.3,73,46)
    if reg:
        r,u,v=reg
        vv=v-.040*u
        distance=rounded(u,vv,25.22,12.23,1.47)
        base=sm(.34,-.33,distance);surround=band(distance,1.2,.79,.28)
        stop=band(distance,-.88,.51,.28)
        border=band(distance,3.18,.27,.25)
        prisms=np.cos(3.57*u+2.04*vv)*np.cos(3.57*u-2.04*vv)
        patina=sat(.44+.39*grain_l[r]+.09*grain[r])
        overlay(rgb[r],surround*.87,[70,66,59]);overlay(rgb[r],border*.86,[118,115,106])
        overlay(rgb[r],base,[152,54,32]);overlay(rgb[r],stop*.61,[193,76,49])
        rgb[r]+=((7*prisms+4.4*grain_l[r]+1.56*grain[r])*base)[...,None]
        dm[r]*=1-sat(base+surround)
        rough[r]+=base*(.311+.052*patina+.035*prisms-rough[r])
        metal[r]+=base*(.183-metal[r]);h[r]+=.27*base-.22*border-.24*surround+.036*prisms*base
        ao[r]*=1-.145*surround
    # The original backpack cover carries twin sewn service welts.
    reg=region(168.0,813,188,276)
    if reg:
        r,u,v=reg
        off=u+.020*v
        cover=band(v,1,113,1.3)
        seam=band(abs(off),57.6,.44,.38)*cover
        braid=band(abs(off),55.67,.43,.31)*cover*sm(-.33,.07,np.sin(v*tau/2.57))
        overlay(rgb[r],seam*.38,[94,93,82]);overlay(rgb[r],braid*.81,[218,207,172])
        h[r]+=.26*braid-.27*seam
    # Chest radio front plane is rotated by 90 degrees in its UV island.
    reg=region(764.3,531.2,37.1,30.5)
    if reg:
        r,v,u=reg;v=-v
        d=rounded(u,v,13.67,15.14,1.02)
        face=sm(.27,-.13,d);line=band(d,-.61,.215,.156)
        panel=rgb[r]
        overlay(panel,face*.67,[124,129,127]);overlay(panel,line*.62,[65,70,70])
        x=band(u,-3.18,6.54,.15);y=band(v,3.1,7.45,.23)
        grooves=sm(-.21,.38,np.cos(v*2.08))*x*y
        overlay(panel,grooves*.82,[55,61,61]);h[r]+=.24*face-.18*line-.32*grooves
        overlay(panel,band(u,-5,4.7,.24)*band(v,-8.56,.81,.17)*.84,[158,65,37])
        dm[r]*=1-face;rough[r]-=.048*face
    # Raised side guard on the instrument, narrow elastomer joint and two captive fasteners.
    reg=region(760,454,50,40)
    if reg:
        r,v,u=reg
        v=-v
        wt=band(u,-4.0,11.55,.27)*band(v,0,16.82,.25)
        pin=(np.hypot(u+10.78,abs(v)-13.05))
        screw=sm(1.69,1.38,pin)
        recess=band(pin,1.77,.28,.16)
        joint=band(u,3.15,.64,.21)*band(v,0,16.88,.28)
        slot=band((u+10.78)+.52*(abs(v)-13.05),0,.27,.17)*screw
        overlay(rgb[r],wt*.27,[125,131,127]);overlay(rgb[r],screw,[103,107,102])
        overlay(rgb[r],recess*.92+slot*.82,[43,48,47])
        overlay(rgb[r],joint*.87,[74,77,71])
        h[r]+=.23*wt-.27*joint-.23*recess-.17*slot+.25*screw
        metal[r]+=screw*(.76-metal[r]);rough[r]-=.07*wt

def pressure_latch(start,end,N,rgb,rough,metal,ao,h,dm,grain_l,grain,vx,vy,vz):
    # Zip chain dimensions measured on the authored forearm UV chart. Coordinates in
    # original texels. Interlocked crowns, polished end facets, tape and two sewn welts.
    d=N/1024
    x1=int(500*d);x2=int(710*d);y1=max(int(527*d),start);y2=min(int(557*d),end)
    if y2>y1:
        r=np.s_[y1-start:y2-start,x1:x2]
        x=(np.arange(x1,x2,dtype='f')[None,:]+.5)/d
        y=(np.arange(y1,y2,dtype='f')[:,None]+.5)/d
        # Machine-satin lock collar. Raised lands and a recessed alignment witness.
        v0=y-539.32-.021*(x-550.)-1.78*np.sin((x-552.)*.038)
        metal_region=sm(.41,.78,metal[r])*sm(503,515,x)*sm(706,693,x)
        core=band(v0,0,6.74,.53)*metal_region
        seat=band(abs(v0),4.01,.48,.24)*metal_region
        land=band(abs(v0),2.96,.35,.32)*metal_region
        mark=band(x+.19*v0,578.3,1.55,.38)*core
        stop=band(x+.19*v0,582.6,.56,.24)*core
        mm=sm(-.46,.67,np.cos((x-569.)*tau/2.21))*band(x,563,5.82,.31)*band(v0,.02,2.51,.26)*core
        coarse=grain_l[r]
        patina=sm(.57,1.71,coarse*.61+grain[r]*.48)*core
        overlay(rgb[r],core*.305,[85,91,91])
        overlay(rgb[r],seat*.83,[42,47,46]);overlay(rgb[r],land*.58,[158,160,151])
        overlay(rgb[r],mark*.89,[169,76,27]);overlay(rgb[r],mm*.73+stop*.79,[55,57,53])
        h[r]+=.061*core-.241*seat+.125*land-.156*mm
        metal[r]*=1-.78*mark-.35*seat
        rough[r]+=.112*mark+.059*mm-.076*land+.027*coarse*core+.063*patina
        ao[r]*=1-.175*seat
    x1=int(502*d);x2=int(708*d);y1=max(int(541*d),start);y2=min(int(654*d),end)
    if y2>y1:
        r=np.s_[y1-start:y2-start,x1:x2]
        x=(np.arange(x1,x2,dtype='f')[None,:]+.5)/d
        y=(np.arange(y1,y2,dtype='f')[:,None]+.5)/d
        u=x-(544.86-.068*(y-548)+.000179*(y-548)**2)+.106*np.sin(.132*y)+.041*np.sin(.659*y)
        v=y-548
        # Splayed circumferential welt along the cuff. It is interrupted at the chain.
        a=y-555-.018*(x-548)-.69*np.sin((x-516)*.049)
        safe=sm(508,519,x)*sm(706,699,x)*sm(9,13,abs(u))*(1-sm(.19,.5,metal[r]))
        seam=band(a,0,3.8,.53)*safe; ed=band(abs(a),3.18,.37,.27)*safe
        top=band(abs(a),2.16,.29,.25)*sm(-.33,.18,np.cos(x*tau/2.14+.18*np.sin(x*.221)))*safe
        overlay(rgb[r],seam*.33,[138,136,125]);overlay(rgb[r],ed*.35,[72,71,64]);overlay(rgb[r],top*.81,[226,218,189])
        h[r]+=.33*seam-.46*ed+.45*top+.036*seam*np.cos(x*5.8)
        # The folded sleeve has two darts easing into the zipper.
        press=sm(562,570,y)*sm(631,618,y)*sm(13.,20.,abs(u))*sm(56,30,abs(u))*dm[r]
        pull=np.cos((y-565)*.518+.042*u+.00068*u**2+.61*np.cos(y*.294))
        nap=sm(.38,.91,pull)*press
        rgb[r]-=(nap*3.83)[...,None];h[r]-=.17*nap
        hem=band(a,0,1.14,.19)*safe
        overlay(rgb[r],hem*.119,[68,67,62]);rough[r]+=.028*top-.104*hem
        # Dense ripstop coating, subtle local abrasion concentrated at the cuff.
        abrasion=sm(589,549,y)*sm(509,529,x)*sm(705,687,x)*dm[r]
        mottle=sm(.55,1.55,grain_l[r]+.16*grain[r])
        overlay(rgb[r],abrasion*(.043+.122*mottle),[117,103,79])
        h[r]+=.082*grain[r]*abrasion;rough[r]+=(grain_l[r]*.04-.046)*abrasion
        # The source teeth are coarse and partially duplicated in its normal. Replace the
        # local slope and contact material only within the measured track.
        inside=sm(547,550,y)*sm(643,638,y)
        tape=band(u,0,8.79,.35)*inside
        dark=band(u,0,4.47,.32)*inside
        piping=band(abs(u),5.13,.36,.32)*inside
        seamline=band(abs(u),7.10,.73,.28)*inside
        sewn=band(abs(u),7.13,.272,.28)*sm(-.46,.22,np.cos(v*tau/2.38+.24*np.sin(v*.35)))*inside
        for ax in (vx,vy):ax[r]*=1-.923*dark
        vz[r]+=(1-vz[r])*.91*dark
        panel=rgb[r]
        overlay(panel,tape*.94,[108,106,96])
        overlay(panel,dark,[30,36,35])
        overlay(panel,piping*.937,[65,65,58])
        overlay(panel,seamline*.59,[72,69,60])
        overlay(panel,sewn*.94,[196,184,157])
        h[r]+=.28*tape-.44*dark+.39*piping+.419*sewn-.113*seamline
        ao[r]*=1-.337*dark-.15*piping
        metal[r]*=1-tape;rough[r]=rough[r]*(1-tape)+tape*.689
        dm[r]*=1-.87*dark
        for side in (1,-1):
            stride=2.50
            q=u*side
            phase=v+(.5*stride if side==1 else 0)+.071*np.sin(v*.31)
            drive=np.floor(phase/stride)
            variation=.5+.5*np.sin(drive*15.371+.039*drive+side*1.32)
            b=phase%stride-.5*stride+.056*(q-2.1)
            foot=rounded(q-2.48,b,1.49,.874,.32)
            head=rounded(q+.084,b,.786,.529,.24)
            shoulder=rounded(q-.79,b,.792,.42,.27)
            S=np.minimum.reduce([foot,head,shoulder])
            tooth=sm(.132,-.162,S)*inside
            highlight=band(S,-.215,.125,.118)*inside
            face=band(q,2.37,.69,.24)*band(b,0,.54,.26)*inside
            crown=sm(.21,-.78,S)*inside
            recess=band(q,3.18,.178,.123)*band(b,0,.461,.177)*inside
            nick=sm(.91,1.8,grain_l[r]+grain[r]*.12)
            overlay(panel,tooth,[116,119,113]);overlay(panel,highlight*.64,[166,162,150])
            overlay(panel,face*.47,[155,162,160]);overlay(panel,recess*.61,[49,57,53])
            panel+=((variation-.48)*tooth*16+nick*tooth*6.2)[...,None]
            h[r]+=.54*tooth+.41*crown+.083*highlight-.279*recess+.11*face+.064*variation*crown
            rough[r]=rough[r]*(1-tooth)+tooth*(.329+.043*grain_l[r]+.093*(.5-variation)-.06*highlight+.068*recess)
            metal[r]=metal[r]*(1-tooth)+tooth*.91
            ao[r]+=tooth*.209-.06*recess
    # Moulded directional grip pips on the dorsal and volar charcoal fabric.
    x1=int(841*d);x2=int(997*d);y1=max(start,int(56*d));y2=min(end,int(317*d))
    if y2>y1:
        r=np.s_[y1-start:y2-start,x1:x2]
        x=(np.arange(x1,x2,dtype='f')[None,:]+.5)/d
        y=(np.arange(y1,y2,dtype='f')[:,None]+.5)/d
        u=x-922;v=y-114
        dorsal=sm(54,69,y)*sm(143,129,y)*sm(864,874,x)*sm(984,971,x)
        inside=sm(232,253,y)*sm(296,286,y)*sm(861,873,x)*sm(955,946,x)
        area=sat(dorsal+inside)*sm(113,76,rgb[r][:,:,0])
        sl=.215
        s=u+v*sl+.33*np.sin(v*.11)+.17*np.cos((u-v)*.152);t=v-u*sl+.21*np.cos(u*.17+v*.06)
        k=np.floor(t/1.97);U=(s+k*1.14)%2.28-1.14;V=t%1.97-.985
        dist=np.hypot(U,V*1.22);dots=sm(.817,.358,dist)*area
        ribs=band(dist,.63,.081,.112)*area
        edge=sm(1.34,.13,dist)*area
        cold=sm(.59,1.42,grain_l[r]+.12*grain[r])
        amt=1-.55*cold
        overlay(rgb[r],dots*amt*.64,[32,37,37])
        overlay(rgb[r],ribs*amt*.24,[84,89,85])
        h[r]+=(.41*dots+.149*edge-.049*ribs)*amt
        dm[r]*=1-.66*dots
        rough[r]-=.131*dots*amt-.024*cold*area
        ao[r]*=1-.07*ribs
        # Matte facing tape makes the perimeter of the orange gusset read as a real splice.
        uu=x-926.8;vv=y-111.0
        qa=uu+.135*vv;qb=vv-.135*uu
        gasket=rounded(qa,qb,28.7,9.69,6.5)
        lip=band(gasket,.84,.48,.19);needle=band(gasket,-1.86,.265,.234)
        slit=band(gasket,.06,.23,.19)
        overlay(rgb[r],lip*.62,[78,66,52]);overlay(rgb[r],slit*.74,[64,60,50])
        h[r]+=.17*lip-.195*slit
        rough[r]-=.057*lip-.066*slit
        ao[r]*=1-.144*slit


