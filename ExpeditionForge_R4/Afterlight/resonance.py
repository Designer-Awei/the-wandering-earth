"""One clock for the full 54 seconds. Print stems across picture transitions before a single mastering pass."""
from testimony import *
from fieldmix import Scene,usage
from scipy.interpolate import PchipInterpolator
OUT=DELIVERY/'Blue'
WAVE='S_PS_Afterlight.wav'
START=32.+1./6.
D=54.
T=clock(D)
def stems():
    z=Scene('Transit')
    # Air resonating in the shaft. A single uninterrupted pressure tail reaches beyond the next two boosters.
    z.sound(146,14.68,42.12,13.84,.483,-25.1,34.,1643.,3.36,5.96,
        pan=(-.06,.32,-.29,.126),envelope=(.24,.65,.98,1.01,.81,.74,.39))
    z.sound(3225,14.41,41.93,15.98,.519,-24.8,89.,2691.,3.5,4.6,
        pan=(.4,-.22,.09,.18),envelope=(.1,.33,.74,.54,1.,1.,.78,.61))
    z.sound(1486,16.77,3.48,9.56,.495,-26.28,413.,6340.,1.711,3.19,
        pan=(-.22,.21,.64,-.57,-.17),envelope=(.27,.55,.51,1.19,.74,.47))
    z.sound(1486,18.42,12.54,9.09,.731,-30.13,181.,4650.,1.583,4.831,pan=(-.47,-.21,-.358,.22))
    z.wash(14.75,13.43,44.,219.,-24.07,atk=3.06,rel=5.21,pan=.05,sway=.163,speed=.116)
    z.wash(17.156,9.81,149.,1179.,-27.12,atk=2.645,rel=3.68,pan=-.19,sway=.265,speed=.083)
    z.wash(18.561,6.78,518.,3217.,-30.88,atk=2.938,rel=3.15,pan=.46,sway=.14,speed=.217)
    # Each bank of start lamps, then the leading pressure front; a lower, broader second crest as we follow it.
    z.stretch(17.831,1.16,-19.41,.532,.784)
    for t,shift,scale in [(17.851,.86,-.64),(21.602,1.,.44)]:
        z.pulse(t,38.68*shift,-12.3+scale,2.373,harm=.306)
        z.sound(1808,t+.015,.0,1.828,.173*shift,-20.644+scale,35.,1325.,.025,.581,pan=-.153)
        z.sound(1806,t+.033,.0,3.355,.191*shift,-19.33+scale,36.,3191.,.033,.923,pan=.192)
        z.sound(1771,t-.071,.0,1.297,.277*shift,-23.12+scale,132.,3870.,.084,.529,pan=.13)
        z.sound(1806,t+.227,.0,2.266,.232*shift,-24.9+scale,53.,1411.,.115,.835,pan=-.344)
        z.hit(t+.049,'bdr1',-17.93+scale,.592,trim=1.6)
    z.stretch(21.552,1.61,-22.83,-.49,.844)
    z.stretch(22.247,1.091,-21.712,.42,.923)
    z.pulse(22.231,51.66,-19.5,1.089)
    # The second booster clears while the filtered pressure wave slowly goes into the orbital sound bed.
    z.sound(3225,26.79,28.971,10.14,.436,-27.75,52.,1202.,1.495,4.29,pan=(-.29,.31,.0))
    z.sound(2118,27.31,.227,8.02,.629,-33.64,227.,4621.,2.456,4.376,pan=(.17,.432,-.221))
    z.wash(28.771,7.782,82.,376.,-27.41,atk=2.571,rel=3.246,pan=.051,sway=.211,speed=.143)
    z.stretch(32.007,1.371,-29.417,-.277,.648)
    z.pulse(32.039,42.31,-23.49,1.772)
    z.conclude(.236,15081.,3.44,25.)
    (OUT/'TransitSources.json').write_text(json.dumps(usage,ensure_ascii=False,indent=1),encoding='utf8')
    # Harmony A7sus – D minor. Keep the open A sounding through the wash of light,
    # and carry D and A into the relative major as the car falls below the horizon.
    b=Pit('HighArc')
    for t,ns,d,g in [(16.961,[33,45,52,60,67],1.903,-4.56),(19.112,[33,45,52,55,64],3.169,-3.07),
        (21.084,[38,45,53,57,65],3.294,.13),(23.462,[34,41,50,57,65],2.78,-4.99),
        (28.816,[33,40,52,57,64],2.27,-5.16),(30.12,[38,45,53,57,62],3.798,-.063),
        (32.191,[29,36,45,53,60],3.49,-2.13)]:
        for i,(which,pan,level)in enumerate([('cb',.05,-23.89),('vc',.29,-25.76),
               ('vla',-.16,-26.49),('vn',.43,-28.34),('vn',-.4,-29.064)]):
            b.note(t+.023*i,which,ns[i],d,level+g,att=.521,rel=.864,pan=pan,
                   expr=(.73,1.,1.08,.96,.728))
        b.note(t+.191,'horn',ns[3],d-.09,-23.47+g,att=.446,rel=.711,pan=-.142)
        b.pad(t+.102,ns[0]-12 if ns[0]>33 else ns[0],d+.17,-24.317+g,att=.56,rel=1.164)
    b.vowel(20.012,57,3.644,-28.8,.166)
    b.vowel(30.09,57,4.681,-28.77,-.353)
    for t,p,g,d in [(21.609,62,-27.8,3.46),(29.946,69,-29.38,3.61),(30.864,64,-28.72,3.11),
                   (31.738,62,-27.89,3.54),(34.001,57,-32.,2.45)]:
        b.note(t,'pno',p,d,g,pan=.086)
    b.conclude(.318,14876.,4.343,25.)
def readpart(k):
    a,hz=sf.read(SND/(k+'.wav'),dtype='float32',always_2d=True)
    assert hz==S and a.shape[1]==2
    return a
def ride(keys,t=T):
    xx,yy=zip(*keys)
    return PchipInterpolator(xx,yy)(np.clip(t,xx[0],xx[-1])).astype('f')[:,None]
def fill(a,offset=0.):
    y=np.zeros((sec(D),2),dtype='f')
    n=sec(offset)
    y[n:n+len(a)]=a
    return y
def mix():
    # Preserve all offsets in samples. Only amplitude and spatial balance change.
    original=readpart('Sky/NoDialogue')
    a=foreground(original)
    y=fill(a)*(1.-ramp(T,20.96,22.51)[:,None])*db(ride([(0.,.63),(5.,-.12),(8.,.23),(12.,-.32),(15.24,-.61),(16.62,-2.23),(17.854,-2.19),(20.81,-2.457),(22.5,-2.11)]))
    # The old print had a hard pressure release at 21.767 and the first bar of the climb came in late.
    # Recover the full reverberation stem here, without its original envelope.
    y+=fill(readpart('Ignition'))*db(-11.132)*ramp(T,20.596,21.93)[:,None]
    y+=fill(readpart('Transit'))*db(ride([(13.,-6.483),(17.85,-2.574),(19.7,-6.372),(21.45,-3.39),(22.106,-3.717),(24.3,-6.497),(26.1,-8.18),(30.7,-3.177),(32.,-3.393),(33.69,-6.49)]))
    y+=fill(readpart('HighArc'))*db(ride([(16.,-5.16),(20.,-4.81),(21.853,-3.61),(23.2,-5.1),(26.,-7.41),(29.85,-4.9),(31.614,-2.381),(34.,-4.537),(36.,-7.89)]))
    y+=fill(readpart('ClimbScore'))*db(ride([(21.5,-4.71),(23.66,-4.125),(25.,-4.176),(28.,-3.716),(30.,-3.787),(32.,-4.621)]))
    y+=fill(readpart('ClimbFX'))*db(ride([(21.6,-6.14),(22.52,-5.139),(24.034,-4.871),(25.926,-6.421),(27.118,-5.22),(29.527,-4.39),(31.203,-4.628),(33.,-5.821)]))
    post=fill(bed(original,START-10.),10.)
    y+=post*ramp(T,31.952,32.516)[:,None]*db(ride([(32.,.784),(34.,.867),(40.,1.246),(42.21,.478),(44.12,-.268),(49.78,-.45),(52.,.28)]))
    # Keep the whole line and its breaths together, with no edits to its time base.
    vo=fill(readpart('Sky/Theatre'),START)
    vo*=db(ride([(32.1,1.93),(33.83,1.93),(34.953,.28),(36.87,.06),(38.5,.58),(41.91,.83)]))
    # The soft first sentence sits over a held chord. Clear the centre, retaining its wide reflections.
    space=ramp(T,30.28,32.283)*(1.-ramp(T,33.31,35.521))
    y*=db(-3.18*space[:,None])
    y-=space[:,None]*.455*lp(y.mean(axis=1),5364.,221.,2)[:,None]
    return y,vo
def contour(a):
    k=sec(.05)
    p=np.mean(a.reshape(-1,k,2)**2,axis=(1,2))
    return 10.*np.log10(1.e-12+uniform_filter1d(p,size=7))
def report(a):
    lv=contour(a)
    return {str(k):[round(float(np.min(lv[int(20*k)-9:int(20*k)+13])),2),round(float(np.max(lv[int(20*k)-9:int(20*k)+13])),2)]for k in [9,17.85,21.64,22.26,25.8,29.5,31.92,33.2,36.2,45.,48.]}
def commit():
    voiceData=json.loads((BOOTH/'Edit.json').read_text(encoding='utf8'))
    assert voiceData['sha256']==sha(READING)
    bed0,v=mix()
    # One slow, channel-linked trim curve. No threshold gate and no motion of the dialogue fader on breaths.
    mid=bed0.mean(axis=1)
    side=lp(.5*(bed0[:,0]-bed0[:,1]),16981.,72.,2)
    y=lp(np.column_stack([mid+side,mid-side]),18945.,24.,2)
    y=fade(y,.065,.451)
    y*=db(ride([(0.,.44),(4.,.34),(7.2,.36),(9.27,.74),(11.03,.33),(14.86,.42),(17.83,-.042),
      (19.,.11),(20.91,.69),(21.74,-.52),(22.321,.27),(23.97,.63),(26.,-.387),(27.4,.137),(29.9,.498),
      (31.57,-.65),(33.23,-1.21),(34.847,.63),(39.,.21),(42.,.11),(45.,-.09),(50.,.04)]))
    out=OUT/WAVE
    gain=0.
    for i in range(3):
        z,g=peakguard((y+v)*db(gain),-2.38)
        sf.write(out,z,S,subtype='PCM_16')
        summary=metrics(out)
        if abs(summary['LUFS']+15.72)<.09:break
        gain+=-15.72-summary['LUFS']
    stats=dict(loudness=summary,source=sha(READING),program=sha(out),n=len(z),rate=S,voice_id=sha(BOOTH/'Theatre.wav'),
        placement=START,advance_samples=sec(START),gain=gain,max_reduction=round(float(-20.*np.log10(g.min())),3),
        db_by_second=[round(rmsd(w),2)for w in np.split(z,54)],rolling_db=report(z))
    stats['voice_snr']={}
    a=lp(v,5379.,287.);b=lp(y,5379.,287.)
    for s,e,title in WINDOWS:
        region=slice(sec(START+s),sec(START+e))
        stats['voice_snr'][title]=round(rmsd(a[region])-rmsd(b[region]),2)
    (OUT/'Mix.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),encoding='utf8')
    (OUT/'Afterlight_Blue.srt').write_text(speechcut(START),encoding='utf-8-sig')
    print(stats['loudness'],stats['max_reduction'],stats['voice_snr'])
    print(stats['db_by_second'])
    print(stats['rolling_db'])
    assert len(z)==2592000 and summary['dBTP']<=-1.8 and np.isfinite(z).all()
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    if 'stems'in sys.argv:stems()
    commit()
