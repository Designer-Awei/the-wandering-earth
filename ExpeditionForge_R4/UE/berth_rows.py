"""Shared cabin reference frame in centimetres. 07A is the native 42 s ascent anchor."""
ROWS={'08':-242.4,'07':-31.2,'06':231.2,'05':442.4}
LANE={'A':111.4,'B':18.}
STARTS={679:'07',687:'08',695:'06',703:'05'}
SEATS=range(679,711)
BACK_RIDE=(111.4,-229.6,140.)
CREW=(18.,-254.0,.46)
def position(i,original):
    p=list(original['xyz'])
    if i in SEATS:
        n=679+(i-679)//8*8
        name=STARTS[n]
        assert original['label'].endswith(name+('A'if i-n<4 else'B'))
        p[1]=ROWS[name]-(19.1 if (i-n)%4==2 else 0.)
    return tuple(p)
def curvepath(k):return '/Game/Polar/Motion/Clips/CV_PS_Aisle_'+k

# The 07 row has a wider knee bay, leaving a separate walking lane on
# the far side of the fixed flower sample. The original sequencer moves
# the petal from this very location, so the bloom never moves on cue.
BOARD=[(0.,-55.,0.,88.),(.113,-51.,47.,97.),(.244,-37.,117.,102.),
       (.345,1.,143.,106.),(.464,61.,145.,108.),(.545,94.,137.,109.),
       (.657,114.,88.,110.),(.748,112.,40.,103.),(.883,111.4,-9.,81.),(1.,111.4,-18.4,76.)]
RELEASE=[(2.008,111.4,-18.4,76.),(2.381,111.4,-5.,90.),(2.551,116.,36.,107.),
         (2.87,116.,101.,119.),(3.055,95.,140.,123.),(3.25,49.,146.,129.),
         (3.493,-6.,140.,127.),(3.715,-48.,111.,124.),(4.041,-76.,21.,126.),(4.288,-87.,-11.6,125.3)]
# The native hip paths of the SH-07 approach and zero-g rise clips, in
# common car coordinates. Subtract these only before the latch takes over.
HIPS_IN=[(0.,-47.6,0.,0.),(.2,-17.6,2.7,0.),(.325,14.4,8.8,0.),(.43,47.4,14.7,0.),
         (.51,68.2,20.2,0.),(.586,85.4,17.8,0.),(.653,100.4,10.8,0.),(.74,109.4,-2.2,0.),
         (.845,111.4,-18.1,0.),(.909,111.4,-21.04,0.),(1.,111.4,-20.9,0.)]
HIPS_OUT=[(2.008,111.4,-20.9,0.),(2.475,111.4,-12.8,0.),(2.568,109.49,-4.3,0.),
          (2.737,95.,11.2,0.),(2.948,69.2,21.8,0.),(3.109,41.7,22.2,0.),(3.37,5.5,8.4,0.),
          (3.705,-37.6,-5.,0.),(4.288,-87.,-11.6,0.)]
RETURN=[(0.,-266.,-41.,168.),(.285,-189.,-97.,172.),(.55,-68.,-125.,171.),
        (.805,64.,-122.,173.),(.958,108.,-139.,172.),(1.15,111.4,-195.,162.),(1.39,*BACK_RIDE)]
CREW_EXIT=[(0.,*CREW),(.3,18.,-233.7,.7),(.65,18.,-191.,1.1),(1.13,15.,-151.,1.06),
           (1.57,-6.,-133.,1.06),(2.26,-74.,-107.,1.06),(3.24,-179.,-27.,1.06),
           (4.1,-275.,45.,1.06),(5.12,-375.,76.,6.5),(5.83,-447.,72.,22.6),(6.47,-520.,68.,7.3),
           (7.19,-613.,65.,1.06),(7.8,-650.,64.,1.06),(11.8,-650.,64.,1.06)]
CREW_FACE=[(0.,0.,90.,0.),(.76,0.,90.,0.),(1.16,0.,103.,0.),(1.79,0.,146.,0.),
           (3.39,0.,147.,0.),(4.21,0.,158.,0.),(5.12,0.,174.,0.),(5.84,0.,182.,0.),
           (7.11,0.,177.,0.),(7.95,0.,166.,0.),(11.8,0.,166.,0.)]
def sample(keys,t):
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    i=next(j for j in range(len(keys)-1) if keys[j][0]<=t<=keys[j+1][0])
    a,b=keys[i],keys[i+1];h=b[0]-a[0];z=(t-a[0])/h
    def tangent(j,x):
        if j==0 or j==len(keys)-1:return 0.
        l,k,r=keys[j-1:j+2]
        p=(k[x]-l[x])/(k[0]-l[0]);q=(r[x]-k[x])/(r[0]-k[0])
        return 2.*p*q/(p+q) if p*q>0 else 0.
    out=[]
    for c in (1,2,3):
        out.append(a[c]+(b[c]-a[c])*z*z*(3.-2.*z)+h*z*(1.-z)*((1.-z)*tangent(i,c)-z*tangent(i+1,c)))
    return tuple(out)
def smooth(t,a,b):
    x=max(0.,min(1.,(t-a)/(b-a)))
    return x*x*(3.-2.*x)
def offset(t,leaving):
    # Residual suit translation. A second correction for the component
    # pivot is computed in the Traveller, from the live eye transform.
    if leaving:
        x,y,_=sample(RELEASE,t);u,v,_=sample(HIPS_OUT,t)
        k=smooth(t,2.28,2.61)*(1.-smooth(t,4.02,4.288))
    else:
        x,y,_=sample(BOARD,t);u,v,_=sample(HIPS_IN,t)
        k=smooth(t,0.,.12)*(1.-smooth(t,.77,.886))
    return (k*(x-u),k*(y-v),0.)
