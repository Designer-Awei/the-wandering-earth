"""Rest-mesh finishing for workwear. Distances in mm, cm or original atlas pixels, as marked.
The masks are rasterized in the original UV0 space and extend a few pixels into the gutters.
"""
from glbread import *
from pressure import sat,sm,band,rounded,unit,raster
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
from optical import paint
TAU=np.float32(np.pi*2)

def identify(mesh):
    p=mesh['POSITION']; t=mesh['indices']; ps,remap=np.unique(p.round(4),axis=0,return_inverse=True)
    ix=remap[t]; i=ix.ravel();j=ix[:,(1,2,0)].ravel()
    mat=csr_matrix((np.ones(len(i),dtype=np.int8),(i,j)),shape=(len(ps),len(ps)))
    k,idv=connected_components(mat,directed=False)
    # Signed normal change at each edge, with welded vertex normals to avoid UV seams.
    ns=unit(np.stack([np.bincount(remap,axis).astype('f') for axis in mesh['NORMAL'].T],axis=1))
    tang=unit(ps[j]-ps[i])
    measure=np.sum(tang*(ns[j]-ns[i]),axis=1)
    ext=np.zeros(len(ps),'f');inn=ext.copy()
    np.maximum.at(ext,i,measure);np.maximum.at(ext,j,measure)
    np.maximum.at(inn,i,-measure);np.maximum.at(inn,j,-measure)
    return idv[remap],ext[remap],inn[remap]
def equipment_field(src,slot,N):
    # packed coverage map. R = semantic material, G/B = convex and concave local edges.
    # Unwrapped UV0 names are preserved. Numbers are component IDs in a sorted positional weld.
    c=src.code
    size=min(2048,N)
    out=np.zeros((size,size,3),np.uint8)
    for m in src.prim(slot):
        mid=m['name'];ids=m['indices']
        labels,cvx,ccv=identify(m)
        chart=labels[ids[:,0]]
        role=np.ones_like(chart)*10
        def mark(codes,value):role[np.isin(chart,codes)]=value
        if c=='A':
            mark([0,18],20);mark([2,3,9,10,16,17],40);mark([5,6,7,8,11,13,14,15],45)
        if mid=='Object_0':
            mark([19],12);mark([6,30,31,40,29,54,11],30)
            mark([20,16,33],50); mark([23,42],60)
            mark([17,32],17);mark([26],22);mark([12,52],35)
            mark([27,51],54)
        if mid=='Object_1':
            mark([42,7,44,41,22,35],50);mark([43],60)
        if mid=='Object_3':
            mark([18],27);mark([0,42],20);mark([40,11,36,13],22);mark([32,14],60)
            mark([19],34);mark([21],33);mark([41,3,43,44],45)
        a=np.rint(m['TEXCOORD_0']*size*8-4).astype(np.int32)
        pix=np.stack([role,sm(.185,.965,cvx[ids].mean(1))*255,sm(.198,.951,ccv[ids].mean(1))*255],axis=1).round().astype(np.uint8)
        for tri,value in zip(a[ids],pix):
            cv.fillConvexPoly(out,tri,tuple(map(int,value)),cv.LINE_8,3)
    empty=np.uint8(out[:,:,0]==0)
    d,lab=cv.distanceTransformWithLabels(empty,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
    ext=(empty>0)&(d<=5.0)
    out[ext]=out[empty==0][lab[ext]-1]
    # No per-triangle steps in the edge field.
    out[:,:,1:]=cv.GaussianBlur(out[:,:,1:],(0,0),2.32)
    return cv.resize(out,(N,N),interpolation=cv.INTER_NEAREST)
def equipment_response(slot,info,u,v,rgb,rough,metal,ao,h,dm,tex,mirror):
    typ=info[:,:,0]
    def keep(*roles):
        w=np.isin(typ,roles).astype('f')
        return cv.GaussianBlur(w,(0,0),.99)
    edge=info[:,:,1].astype('f')/255; inner=info[:,:,2].astype('f')/255
    grain=tex['grain'];coarse=tex['broad'];fib=tex['weave']
    A=slot=='Spacesuit'
    bloom=sat(.47+.59*coarse+.17*grain)
    hand=keep(20)
    if A:
        hardware=keep(40,45)
        hard=np.maximum(hardware,.92*metal)*(1-hand)
        keeper=keep(40)
        paint(rgb,[126,131,131],keeper*.48)
        brush=np.cos((v+.24*np.sin(u*.12))*TAU*1.18)
        rough+=keeper*(.019*brush-.093*edge+.027*grain)
        # Modest variance on the titanium lock ring. Fine concentric tool marks follow UV0.
        ring=sm(489.,510.,u)*sm(713.,694.,u)*sm(529.,535.,v)*sm(553.,546.,v)*hard
        rough+=ring*(.071+.022*brush)
        rgb+=((4.1*coarse+2.6*grain-21)*ring)[...,None]
        h+=ring*brush*.062
        body=keep(10)
        dm+=body*dm*.04
    elif slot=='material_2':
        hard=keep(27,33,34,45)
        white_seal=keep(27)*(1-mirror)
        paint(rgb,[183,181,169],white_seal*.52)
        rough+=white_seal*(.622-rough)
        dm+=white_seal*(.49-dm)
        # Padded shoulder tabs, sealed zipper tapes and the soft thigh covers.
        tabs=keep(22)
        paint(rgb,[162,165,161],tabs*.39)
        rough+=tabs*.052
        lining=keep(34);paint(rgb,[59,64,63],lining*.58)
        ring=keep(45);colour=keep(33)
        rough+=ring*.053+colour*.037
        metal+=ring*.091
        brush=np.cos((u+.094*np.sin(v*.4))*TAU*1.04)
        h+=ring*(.033*brush+.017*grain)
        rgb+=((2.5*brush+4.6*coarse-6.2)*ring)[...,None]
        paint(rgb,[155,67,46],colour*.19)
    else:
        hard=keep(30,35); shell=keep(30); gasket=keep(60); soft=keep(12,17)
        nylon=keep(50);hose=keep(54);canvas=keep(22)
        paint(rgb,[158,162,153],canvas*.46)
        paint(rgb,[190,189,176],soft*.26)
        paint(rgb,[122,122,113],nylon*.63)
        paint(rgb,[160,160,151],hose*.39)
        paint(rgb,[35,43,44],gasket*.45)
        # Cold hard shell against warmer pressure cloth. Finish changes at geometric edges.
        white=sm(99,159,rgb[:,:,1])*shell
        paint(rgb,[183,187,180],white*.56)
        metal+=gasket*(.052-metal)+shell*(.086-metal)+nylon*(.009-metal)+hose*(.026-metal)
        rough+=gasket*(.58-rough)+shell*(.365-rough)+nylon*(.681-rough)+soft*(.747-rough)+hose*(.49-rough)
        dm+=nylon*(.94-dm)+shell*(.019-dm)+gasket*(.08-dm)+hose*(.13-dm)+soft*(.72-dm)
        patch=((u>904)&(u<937)&(v>327)&(v<850)).astype('f')*nylon
        tape=band(u,920.49,14.95,.32)*patch
        thread=band(abs(u-920.34),11.44,.33,.28)*sm(-.4,.35,np.cos(v*TAU/2.73))*patch
        selvedge=band(abs(u-920.34),12.92,.81,.50)*patch
        rib=np.cos(v*TAU*.927+.086*np.sin(u*.316))
        paint(rgb,[72,73,65],selvedge*.4);paint(rgb,[212,201,165],thread*.81)
        h+=(.20*tape+.28*thread+.103*selvedge+.05*nylon*rib)
        rgb+=((2.5*rib+1.8*fib)*nylon)[...,None]
    # Low-cost edge polish, occlusion and restrained scuffing near real geometric transitions.
    hard=sat(hard)
    luma=rgb[:,:,1]
    crease=inner*(.41+.59*hard)
    wear=sat(edge*(.14+.66*bloom)*hard)
    exposed=sat((edge-.44)*2.4)*sm(.49,.95,bloom)*hard
    rgb+=((3.64*edge-13*crease+2.8*bloom*edge)*(1-hand*.51))[...,None]
    paint(rgb,[134,136,130],wear*.17)
    rough+=.058*crease-.097*wear-.065*exposed
    metal+=(.74-metal)*exposed*.54
    ao*=1-.153*crease
    h+=.063*crease*grain-.061*exposed
def fabric_layout(src,N):
    # Restrict the large-area quilting to B's upper body and hood. The arm and gloves
    # use their own frames in markings.py and pressure.py.
    m=next(src.prim('material_2'));labels,_,_=identify(m)
    p=m['POSITION'];uv=m['TEXCOORD_0'];t=m['indices'];n=m['NORMAL']
    ok=np.isin(labels[t[:,0]],[9,11,40])&(p[t,1].max(axis=1)>112)&(np.abs(p[t,0]).min(axis=1)<47)
    idx,z=raster(uv,t[ok],np.column_stack([p,n]),N)
    X,Y,Z=z[:,:3].T;nx,ny,nz=unit(z[:,3:6]).T
    # -X and +X halves need distinct sleeve abrasion but the same load-bearing structure.
    x=abs(X)
    face=sm(.14,.56,nz)
    coat=sm(112.,120.,Y)*sm(25,21,x)*sm(204,199,Y)*face
    collar=np.hypot(X*.83,(Y-205.5)*1.06)-17.9
    high=sm(166,186,Y)*coat
    lip=band(collar,0,.33,.18)*high
    rim=band(collar,1.23,.46,.19)*high
    arc=np.arctan2(Y-205.5,X*.83)
    topthread=band(collar,1.83,.117,.127)*sm(-.45,.15,np.cos(arc*171))*high
    side_x=x-(13.57+.063*(Y-148)+.79*np.sin((Y-119)*.13))
    side=band(side_x,0,.156,.162)*coat*sm(203,190,Y)
    side_trim=band(side_x,-.57,.226,.196)*coat*sm(203,190,Y)
    branch=sm(116,124,Y)*sm(170,165,Y)*coat
    centre=band(x,.70,.39,.206)*branch
    c_pleat=band(x,1.53,.12,.122)*branch
    needle=band(x,1.96,.117,.13)*sm(-.41,.19,np.cos(Y*TAU*1.35))*branch
    # Baffle edge under the chest module. The cut darts ease into the side panel.
    fold=Y-148-.079*x-.015*x*x
    fold2=Y-135.8+.0135*(x-8.1)**2
    panels=sm(133.,140.,Y)*sm(160.,153.,Y)*coat
    overlap=band(fold,0,.21,.19)*panels
    overlap2=band(fold,.83,.27,.23)*panels
    reinforcement=band(fold2,.22,.22,.178)*coat*sm(19.,15.,x)
    underside=band(fold2,1.07,.46,.28)*coat*sm(19.,15.,x)
    # Fabric gathers are irregular and attenuate outside each supporting seam.
    wrinkles=np.sin(Y*.63+X*.089+.49*np.sin((Y-109)*.43+X*.14)+.12*Z)
    fine=np.cos(Y*1.34+.56*wrinkles+.0112*x*x+.15*Z)
    crinkle=(.5*wrinkles+.5*fine)*coat*(.36+.64*sm(.0,.9,abs(nx)))
    split=sm(27,39,x)*sm(50,44,x)*sm(191,198,Y)
    shoulder=band(Z,-8.4,5.96,.36)*split
    run=band(abs(Z+8.4),5.47,.127,.154)*split
    d=np.column_stack([lip+overlap+side+reinforcement,rim+overlap2+side_trim+underside,topthread+needle,
        centre,c_pleat,crinkle,shoulder,run]).astype('f')
    keep=np.max(abs(d),axis=1)>.0001
    return idx[keep],d[keep]
def cover_stitch(field,s,e,N,rgb,rough,metal,ao,h,dm,tex):
    idx,a=field
    start,end=np.searchsorted(idx,[s*N,e*N])
    if start==end:return
    q=np.unravel_index(idx[start:end]-s*N,rough.shape)
    edge,binding,sewn,seal,fold,curl,tab,thread=a[start:end].T
    patch=rgb[q].copy()
    paint(patch,[97,98,88],sat(edge*.47+seal*.27+fold*.34+thread*.41))
    paint(patch,[216,209,180],sat(sewn*.88+binding*.29))
    paint(patch,[161,164,155],tab*.296)
    patch+=(3.0*curl)[:,None]
    rgb[q]=patch
    ao[q]*=1-sat(.115*edge+.051*seal+.043*fold)
    h[q]+=-.34*edge+.26*binding+.27*sewn+.31*seal-.16*fold+.21*curl+.22*tab-.26*thread
    rough[q]+=.056*curl-.068*seal-.038*binding

def digits07(x,y):
    # Rounded industrial numerals with the same cap height and stroke as the EVA 03 plate.
    zero=rounded(x+.338,y,.291,.5,.153)
    z=sm(.013,-.013,zero)*(1-sm(.013,-.013,zero+.135))
    cap=sm(.013,-.013,rounded(x-.313,y+.434,.295,.068,.017))
    slash=band(x+.433*y,.365,.077,.016)*sm(-.485,-.399,y)*sm(.504,.484,y)
    return np.maximum(z,np.maximum(cap,slash))

def identity(start,end,N,rgb,rough,metal,ao,h,dm,vx,vy,vz,proc):
    # Front and rear plates use oppositely oriented charts. Both read left-to-right
    # on the assembled suit. The production variant carries the driver's 07 unit number.
    d=N/1024
    for center_x,center_y in [(224.5,323.5),(844.,660.)]:
        x1=int((center_x-55)*d);x2=int((center_x+55)*d)
        y1=max(start,int((center_y-33)*d));y2=min(end,int((center_y+33)*d))
        if y2<=y1:continue
        r=np.s_[y1-start:y2-start,x1:x2]
        u=(np.arange(x1,x2,dtype='f')[None,:]+.5)/d-center_x
        v=center_y-(np.arange(y1,y2,dtype='f')[:,None]+.5)/d
        cover=sm(1.73,-.90,rounded(u,v,46.5,22.6,9.4))
        # Textured matte fabric extends through the former emblem area.
        field=rgb[r];noise=proc['grain'][r];broad=proc['broad'][r];fibre=proc['weave'][r]
        paint(field,[53,56,54],cover)
        field+=((2.85*broad+1.3*noise+4.36*fibre)*cover)[...,None]
        dm[r]+=(.54-dm[r])*cover
        rough[r]+=(.59+.022*broad+.0077*noise-rough[r])*cover
        metal[r]*=1-cover*.98
        h[r]+=(.158*fibre+.053*noise-h[r])*cover
        ao[r]+=(.989-ao[r])*cover
        vx[r]*=1-.93*cover;vy[r]*=1-.93*cover;vz[r]+=cover*(1-vz[r])
        # Low-profile sewn fabric identifier, retaining the original orange/grey palette.
        plate=rounded(u,v,30.8,18.9,2.4)
        base=sm(.26,-.19,plate);edge=band(plate,-.69,.31,.17)
        inner=sm(-1.13,-1.61,plate)
        seam=band(plate,-1.79,.19,.164)
        thread=seam*sm(-.25,.17,np.cos((u+v)*TAU/2.053))
        paint(field,[92,94,87],base*.79);paint(field,[41,46,45],inner)
        paint(field,[43,47,43],edge*.63);paint(field,[165,159,133],thread*.76)
        units=digits07((u+7.87)/21.65,v/22.75)
        sign=sm(.155,-.165,rounded(u-9.41,v,1.52,10.51,.33))
        rail=band(u,18.58,5.05,.22)
        ticks=band(v,9.45,.89,.17)*rail
        ticks+=band(v,-9.78,.385,.17)*rail
        bars=sm(.06,.48,np.cos((u-16)*3.23))*band(v,-2.10,3.76,.24)*rail
        paint(field,[211,210,187],units*(1-.25*proc['stain'][r]))
        paint(field,[184,81,35],sign*.97+ticks*.70)
        paint(field,[140,147,135],bars*.84)
        h[r]+=.393*base-.181*edge+.187*thread+.068*units+.073*sign
        rough[r]+=.073*inner-.083*units-.081*sign
        ao[r]*=1-.076*edge
        dm[r]+=(.88-dm[r])*base
        field+=((broad*3.13+fibre*4.07+noise*1.73)*base)[...,None]


