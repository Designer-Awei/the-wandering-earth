"""Location recordings, designed transients and turbine pressure. All times in seconds."""
from score import *
import csv
from functools import lru_cache
BANK=ROOT.parent/'SoundLab'
credits={r[1]:r for r in list(csv.reader((BANK/'Credits.csv').open(encoding='utf8')))[1:]if 'BigSoundBank'in r[1]}
usage={}
@lru_cache(maxsize=14)
def master(k):
    path='Sources/BigSoundBank/%04d.wav'%k
    info=credits[path];f=BANK/path
    assert info[3].strip()=='CC0' and hashlib.sha256(f.read_bytes()).hexdigest()==info[5]
    usage[path]=dict(composer=info[2],licence=info[3],link=info[4],hash=info[5])
    with sf.SoundFile(f)as file:return file.read(dtype='float32',always_2d=True).mean(axis=1),file.samplerate
def capture(k,begin,d,speed,lo,hi,att,rel,reverse):
    raw,sr=master(k)
    p=round(begin*sr);frames=round(d*speed*sr)
    if p<0 or p+frames>len(raw):raise ValueError((k,begin,d,speed,len(raw)/sr))
    x=raw[p:p+frames]
    if reverse:x=x[::-1]
    a=lp(warp(x,speed*sr/S),hi,lo)
    a=fade(a,.001,.007)
    return fade(a/max(velo(a,92),.35*velo(a,99),1.e-6),att,rel)
def follow(x,xyz):
    vals=[]
    for i in range(xyz.shape[1]):vals.append(np.interp(x,np.linspace(0.,1.,len(xyz)),xyz[:,i]))
    return np.array(vals).T
class Scene(Pit):
    def sound(self,k,t,begin,d,speed,g,lo=43.,hi=10540.,att=.009,rel=.116,pan=0.,envelope=None,back=False):
        data=capture(k,begin,d,speed,lo,hi,att,rel,back)
        self.notes.append([round(float(t),4),k,begin,d,round(speed,3),round(g,3)])
        u=np.linspace(0.,1.,len(data),dtype='f')
        if isinstance(pan,tuple):pan=np.interp(u,np.linspace(0.,1.,len(pan)),pan).astype('f')
        if envelope:data*=np.interp(u,np.linspace(0.,1.,len(envelope)),envelope).astype('f')
        self.put(t,data,g,pan)
    def pulse(self,t,base=43.2,g=-14.,time=1.65,harm=.27):
        self.beat(t,time,base*3.128,base,g,k=.088,atk=.012,dec=time*.348,harm=harm)
        self.beat(t+.044,time*.568,base*5.17,base*1.9,g-4.1,k=.038,atk=.0023,dec=time*.095,harm=.354)
    def stretch(self,t0,span,level,pan,air=1.):
        # Accelerating near pass, then a much shorter receding tail.
        t=clock(span)
        tau=span*.602
        measure=(t-tau)/span
        gain=1./(1.+(np.abs(measure)*9.)**2.13)
        doppler=.764-1.4*measure
        ph=TAU*np.cumsum(np.maximum(.061,doppler)*(126.*air/S),dtype='d')
        breath=.68*white(span,80.,435.*air)+.355*white(span,380.,1900.*air)+.11*white(span,1960.,7994.)
        breath+=.24*np.sin(ph)+.14*np.sin(2.91*ph+.434)
        self.put(t0-tau,fade(breath*gain,.12,.12),level,pan*np.tanh((t-tau)*9./span))
def road():
    s=Scene('Pass')
    # Long real engine recordings are crossfaded as the truck recedes.
    s.sound(967,.0,2.32,6.91,.767,-18.38,34.,816.,.23,1.65,pan=(-.18,.1,.21,.05,-.19,-.36),
            envelope=(1.15,1.,.95,.98,.852,.65,.38,.062))
    s.sound(1146,.061,16.72,7.3,.835,-18.79,51.,3683.,.353,1.37,pan=(.09,.33,.37,.23,-.18,-.41),
            envelope=(.86,1.119,1.41,1.11,.83,.79,.18))
    s.sound(1443,.04,15.12,8.76,.616,-22.01,28.,324.,.081,2.53,pan=(-.03,.08,.12,.017,-.04))
    s.sound(1284,.016,3.26,5.12,.691,-24.11,232.,6148.,.448,1.12,pan=(.415,.194,-.311,-.641))
    s.sound(359,.04,1.24,3.59,.744,-31.31,85.,4252.,.163,.589,pan=(-.57,-.38,.11))
    s.sound(2205,.61,.175,1.9,.77,-25.6,131.,3482.,.036,.38,pan=-.534)
    s.sound(2206,1.563,.149,1.227,.792,-28.93,178.,6987.,.144,.427,pan=.46)
    s.sound(1231,2.11,3.6,2.65,.877,-34.46,385.,5280.,.262,.47,pan=-.22)
    for i in range(20):
        t=.215+i*.183
        s.beat(t,.247,145.,79.,-28.31-2.7*(i%3)-.26*i,pan=.35*math.cos(i*.52),k=.027,atk=.006,dec=.083,harm=.3)
    for i,when in enumerate((2.89,3.348,3.822,4.57,5.32,6.707,7.448,7.798,8.274)):
        s.stretch(when,.397 if i<5 else .743,-25.32 if i<5 else -18.8,(-.713,.734)[i%2],.968+i*.047)
    s.stretch(7.458,1.424,-15.67,-.691,.854)
    s.sound(1776,7.283,.0,1.97,.425,-23.1,90.,2986.,.04,.57,pan=(.52,.021,-.38))
    s.sound(2359,6.736,.46,2.316,.463,-28.31,93.,3100.,.28,1.14,pan=-.2)
    s.pulse(7.441,43.87,-14.7,1.336)
    return s.conclude(.153,13380.,2.4,29.)
def snow():
    s=Scene('Wind')
    s.sound(146,.011,45.67,13.32,.92,-20.04,71.,5130.,.21,2.77,pan=(-.34,-.657,-.13,.361,.77),
        envelope=(1.24,.81,.7,.86,1.11,.62,.91,1.))
    s.sound(146,.0,6.01,16.86,.735,-21.52,42.,5445.,.36,2.8,pan=(.57,.92,.331,-.153,-.75,-.681))
    s.sound(155,.032,16.111,9.19,1.14,-25.44,218.,6980.,.61,1.21,pan=(-.68,-.53,.198,.817))
    s.sound(155,6.403,23.67,11.27,.736,-26.49,162.,4389.,1.71,1.932,pan=(.75,.34,.144,-.78))
    s.sound(1714,1.98,27.62,12.68,.944,-25.11,77.,1807.,1.1,3.016,pan=.29)
    s.sound(1486,.16,3.984,4.66,.76,-33.4,1394.,8767.,.63,1.99,pan=(-.62,.26,.39))
    s.wash(6.616,2.06,62.,641.,-23.6,atk=.77,rel=.931,pan=.071,sway=.688)
    s.wash(9.011,5.91,833.,7244.,-31.71,atk=1.913,rel=1.061,pan=.04,sway=.545,speed=.32)
    return s.conclude(.121,13920.,3.1,36.)
def thrust():
    s=Scene('Ignition')
    s.sound(3224,5.892,18.63,15.973,.672,-17.07,24.,551.,2.391,1.13,pan=.13,envelope=(.47,.89,1.17,.58,.991,1.14))
    s.sound(3225,7.386,63.,14.492,.489,-22.67,34.,1957.,2.099,.6,pan=-.391)
    s.sound(1032,8.68,2.14,9.02,.636,-23.03,56.,1480.,.922,1.29,pan=(-.41,.818,.44,-.31))
    s.sound(709,8.71,.13,6.979,1.13,-27.91,82.,4284.,1.132,.99,pan=(.617,-.524))
    s.sound(2118,13.066,.932,8.429,1.,-28.99,83.,7682.,1.03,.661,pan=-.267)
    for j in range(11):
        t=8.58+j*.479
        s.stretch(t,.487+(j%3)*.113,-25.27+(j%4)*1.46,(-1)**j*.866,1.4-.061*j)
        if j%3==0:
            s.sound(1773,t-.041,.0,1.116,.573,-26.37,84.,3960.,.003,.239,pan=.51*math.cos(j*1.43))
    s.pulse(10.66,39.,-16.54,1.331)
    s.stretch(12.975,1.868,-16.33,-.779,.537)
    s.sound(1806,12.885,.0,2.157,.292,-21.11,38.,1271.,.032,.396)
    s.sound(2205,14.77,.032,2.78,.437,-24.84,164.,3410.,.026,.686,pan=(-.474,.37))
    for j in range(9):
        t=15.08+j*.184
        pos=np.sin(j*2.*np.pi/9.+.13)*.744
        s.sound(3061+(j%3),t-.058,.0,.585,.588+.03*j,-27.4+j*.65,64.,3728.,.015,.28,pan=pos)
        s.sound(1771,t-.032,.0,.603,.765+.024*j,-26.44+j*.338,64.,3728.,.011,.343,pan=-pos)
        s.beat(t,.522,221.,56.41+.36*j,-22.4+j*.36,k=.06,atk=.009,dec=.195,pan=pos*.29,harm=.41)
    s.pulse(16.714,38.09,-12.04,2.11)
    s.sound(1808,16.657,.0,1.54,.196,-19.22,41.,1924.,.035,.33,pan=.081)
    s.sound(1806,16.748,.0,2.68,.237,-21.81,39.,2552.,.024,.791,pan=-.12)
    for j in range(3):
        s.sound(146,15.041+j*.41,39.35+j*5.04,6.691-j*.56,.37+j*.098,-23.+j,34.,1394.,1.18,.91,pan=.413*(j-1))
    for i,p in enumerate([-.53,.478,-.051]):
        t=clock(6.84)
        hz=(51.2+8.9*i)*2**((t*.267)+.078*np.sin(4.*t+i))*(1.+.008*i)
        ph=TAU*np.cumsum(hz)/S
        wave=np.sin(ph)+.194*np.sin(2.*ph+.083)+.096*np.sin(4.*ph+.143)+.047*np.sin(7.*ph+.064)
        s.put(15.126,fade(wave*(.37+.56*(t/6.84)**2.),1.331,.38),-25.17+i*.37,p)
    s.wash(16.398,5.431,66.,341.,-19.22,atk=.681,rel=.683,pan=-.09,sway=.38,speed=.78)
    s.wash(17.066,4.853,385.,3427.,-22.88,atk=2.156,rel=.367,pan=.077,sway=.66,speed=1.14)
    s.sound(1486,17.091,.63,4.75,.539,-26.51,972.,7380.,2.758,.32,pan=.476)
    s.sound(1486,18.414,13.126,3.442,.972,-27.44,724.,9012.,1.992,.321,pan=-.58)
    s.pulse(18.974,51.94,-17.414,1.634)
    s.stretch(20.685,1.931,-17.71,.533,1.227)
    s.sound(1806,21.616,.0,2.972,.205,-18.93,28.,461.,.027,1.68)
    s.pulse(21.663,36.708,-9.27,1.256)
    x=s.conclude(.259,11690.,3.719,23.)
    t=clock(44.)
    x*=1.-.913*ramp(t,21.767,22.144)[:,None]
    return x
def distant():
    s=Scene('Trails')
    s.wash(21.94,3.963,1421.,3931.,-34.881,atk=.923,rel=1.31,pan=.05,sway=.74)
    s.pad(22.091,38,5.39,-25.34,att=.93,rel=1.62)
    s.pad(23.44,45,3.74,-29.14,pan=.479,detune=-.18)
    for j in range(8):
        t=23.511+j*.836
        s.stretch(t,1.476,-30.74+j*.3,(-1)**j*.826,2.13-.114*j)
        s.pulse(t+.264,36.71,-26.56+j*.14,.915)
    for t,g,f,span,pan in [(24.,-16.3,43.72,1.78,-.1),(26.487,-15.32,45.38,2.34,.15),
            (29.067,-17.28,44.73,2.17,-.1),(32.11,-15.53,41.24,2.3,.096),(36.69,-12.86,39.25,1.95,.07)]:
        s.pulse(t,f,g,span)
    # A restrained ship resonator as the rotating structure eclipses the planet.
    s.sound(3225,33.997,24.22,8.693,.523,-23.17,32.,476.,1.812,2.957,pan=(.2,-.418,.643))
    for i,(t,g,length)in enumerate([(34.66,-21.,1.363),(35.52,-25.,.88),(36.32,-18.3,.926),(36.714,-15.9,1.313),(37.364,-18.411,1.117),(38.028,-23.51,1.284)]):
        p=(-1.)**i*.711
        s.stretch(t,length,g,p,.468+i*.126)
        s.sound(1773 if i%2 else 1771,t-.067,0.,1.831,.339,g-6.7,37.,1197.,.119,.77,pan=-p)
    s.bell(38.898,440.,-29.9,3.115,.27)
    s.bell(40.071,587.33,-27.8,3.369,-.182)
    s.bell(40.121,880.,-35.,3.661,.277)
    return s.conclude(.397,10160.,4.189,26.)
def effects():
    tracks=[road(),snow(),thrust(),distant()]
    mix=sum(t*db(g)for t,g in zip(tracks,[.13,-1.53,-.94,-1.54]))
    sf.write(SND/'Effects.wav',fade(mix,.19,1.826),S,subtype='FLOAT')
    (SND/'FieldSources.json').write_text(json.dumps(usage,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':effects()
