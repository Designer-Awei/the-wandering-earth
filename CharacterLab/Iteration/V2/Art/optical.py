"""Optical coatings, visor film and helmet hardware — no image of a light source is baked."""
from glbread import np,cv
from pressure import band,sat,rounded,sm
PI=np.float32(np.pi)
def paint(im,col,mask):
    im+=(np.array(col,'f')-im)*mask[...,None]
def lens_options(slot):
    if slot=='Glass':
        return dict(coat_tint=[.051,.117,.155],coat_mix=.405,coat_exponent=2.27)
    return dict(coat_tint=[.31,.22,.113],coat_mix=.535,coat_exponent=2.18,coat_mask='B/T_B_material_2_Optics.png')
def evalens(sr,sg,gloss,luma):
    return sm(.29,.41,sr)*sm(.035,.093,sr-sg)*sm(.27,.205,sr-sg)*sm(.84,.94,gloss)*sm(93,27,luma)
def smoked_glass(u,v,one,tex):
    # UV0 is mirrored across the centreline of the face. The upper optical bar uses
    # the narrow chart rotated 90 degrees at the right-hand edge.
    x=(u-879.)/873.;y=(v-473.)/492.
    flank=sm(.64,1.0,abs(x))
    seals=sm(.763,.97,np.maximum(abs(y),abs(x)))
    component=sm(881.,894.,u)*sm(364.,351.,v)
    shade=sat(.75*flank+.27*seals)
    broad=tex['broad'];fine=tex['grain']
    rgb=np.empty((*one.shape,3),dtype='f');rgb[:]=[84,87,89]
    paint(rgb,[59,73,80],shade*.89)
    paint(rgb,[39,49,57],component)
    # A thin recoatable optical layer, not an embossed screen. A fraction of a pixel
    # of long-wave slope survives the 8-bit tangent encoding. Rim wear is localized.
    wiper=np.hypot((u-876)*.87,v+839)
    rub=np.sin(wiper*.064+.52*np.sin(u*.021))*.5+.5
    mic=tex['scratch']*(.3+.7*seals)
    rough=.126+.025*seals+.013*flank+.00361*broad+.0024*fine+.022*mic+.003*seals*rub
    rough+=component*.046
    metal=one*.947-component*.137
    rgb+=((.44*broad+.32*seals*rub+mic*4))[...,None]
    microbend=np.sin(x*3.2+.56*np.sin(y*2.07))*.0028
    vx=microbend+(.00083*broad+.00045*fine)
    vy=np.cos(y*3.77-.61*x*x)*.0025+.00063*broad
    h=.006*mic
    # Top bar keeps a very low-contrast recessed optical aperture pair.
    lens=np.hypot(u-944,v-198)
    stop=sm(29.3,26.,lens)*component
    iris=sm(23.,19.,lens)*component
    thread=band(lens,29.8,.94,.81)*component
    ridges=stop*(1-iris)*np.sin(lens*3.15)
    paint(rgb,[28,32,32],stop)
    paint(rgb,[57,88,96],iris)
    paint(rgb,[95,112,114],thread)
    rough+=.10*(stop-iris)+.014*ridges+.05*thread
    h-=.24*stop-.14*thread+.044*ridges
    return rgb,rough,metal,vx,vy,one.copy(),h
def solar_glass(u,v,mask,rgb,rough,metal,ao,h,vx,vy,vz,tex):
    if not np.max(mask)>.001:return
    x=(u-393.5)/88.5;y=(v-544.)/112.
    radius=np.hypot(x,y)
    edge=sm(.68,.994,radius)
    paint(rgb,[149,103,55],mask)
    paint(rgb,[119,80,47],mask*edge*.70)
    stain=tex['stain']*edge
    rough[...]+=mask*(.142+.024*edge+.0045*tex['broad']+.018*stain+.011*tex['scratch']-rough)
    metal[...]+=mask*(.919-metal)
    h*=1-mask*.996
    vx*=1-mask*.881;vy*=1-mask*.881;vz+=mask*(1-vz)
    ao+=mask*(1-ao)
def helmet_hardware(u,v,rgb,rough,metal,h,ao,tex):
    # The original retention knob is a separate circular face, with metal exposed at the ridges.
    sx=u-393.4;sy=v-87.5
    rad=np.hypot(sx,sy);theta=np.arctan2(sy,sx)
    boundary=sm(51,49,rad)
    ring=band(rad,43.6,2.,.52)
    bevel=band(rad,40.2,.75,.52)
    cut=band(rad,47.15,.75,.57)
    witness=band(rad,43.4,1.92,.43)*sm(.3,.87,np.cos(48*theta))
    inner=sm(28.8,28.1,rad)
    button=sm(18.75,18,rad)
    bar=band(sx+sy*.41,0,1.44,.41)*sm(12,9,rad)
    paint(rgb,[91,97,95],ring);paint(rgb,[146,141,126],witness*.88)
    paint(rgb,[41,43,42],cut*.94);paint(rgb,[140,145,143],bevel*.67)
    paint(rgb,[43,48,48],inner*.87);paint(rgb,[118,121,114],button)
    paint(rgb,[65,66,61],bar*.81)
    metal+=ring*(.82-metal)+button*(.73-metal)
    rough+=boundary*.026+witness*.13+ring*(-.085)+bar*.20
    h+=.34*ring+.32*bevel-.32*cut-.13*witness+.27*button-.42*bar
    # Chin vent. Millimetre slots follow the mirrored curved strip, with an Elastomer lining.
    dist=149.18-v+.02*(u-570)
    upper=u-566.51-.024*dist
    panel=rounded(dist,upper,47.64,24.02,6.8)
    seal=band(panel,-.77,.83,.66);film=sm(-1.59,-2.39,panel)
    paint(rgb,[116,123,121],seal*.83)
    paint(rgb,[135,139,131],film*.74)
    h+=-.33*seal+.22*film
    for j in (0,1,2):
        d=rounded(dist-16.6,upper+11.1-j*10.8,13.,2.63,1.4)
        hole=sm(.48,-.61,d);bead=band(d,.69,.41,.49)
        paint(rgb,[42,48,48],hole*.94)
        paint(rgb,[190,187,174],bead*.78)
        h+=-.68*hole+.26*bead;ao*=1-.24*hole
        rough+=hole*.21
    bolt=np.hypot(dist-39.4,upper)
    boltface=sm(4.08,3.37,bolt)
    paint(rgb,[70,74,71],boltface);h-=.27*boltface
    # Small recessed screen in the forehead bezel, sourced from the actual black inset.
    q=sm(351,282,u)*sm(247,313,v)*sm(410,361,v)
    paint(rgb,[55,62,62],q*.19)
    wear=sm(.45,1.43,tex['broad'])*sm(.52,.90,tex['broad']+.16*tex['grain'])
    rough+=wear*.024

