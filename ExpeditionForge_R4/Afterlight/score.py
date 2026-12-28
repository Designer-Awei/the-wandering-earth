"""A 44s score, Ash and Orbit. Original notes and timings. No temp track is sampled."""
import os,sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SND=ROOT/'Mix';SND.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT.parent.parent/'ExpeditionForge/Editorial'))
from orchestra import *
import soundfile as sf
def sources():
    files=json.loads((INST.parent/'Library.json').read_text(encoding='utf8'))
    record={}
    for k,v in files.items():
        x=(INST/(k+'.wav')).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(x)).encode('ascii')+b'\x00'+x).hexdigest()==v['sha']
        record[k]={'file':v['path'],'git_blob':v['sha'],'collection':'VSCO 2 Community Edition','licence':'CC0'}
    (SND/'Instruments.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
    return record
class Pit(Mix):
    def __init__(self,part):
        super().__init__(44.)
        self.part=part
        self.notes=[]
    def note(self,t,name,n,d,g=-26.,**kw):
        self.notes.append([round(float(t),4),name,int(n),round(float(d),5),round(float(g),2)])
        super().note(t,name,n,d,g,**kw)
    def pad(self,t,n,d,g=-30.,pan=0.,detune=.0,att=.53,rel=.61):
        f=440.*(2.**((n-69.+detune*.01)/12.))
        secs=clock(d)
        theta=TAU*f*secs+.031*np.sin(16.7*secs)+.111*np.sin(6.1*secs)
        x=np.sin(theta)+.32*np.sin(2.*theta+.415)+.149*np.sin(4.*theta+.785)+.036*np.cos(7.01*theta)
        self.put(t,fade(np.tanh(x*.827),att,rel),g,pan)
    def vowel(self,t,n,d,g,pan=0.,bright=1.):
        # Five detuned registers sharing breathing envelopes, with independent vibrato.
        self.notes.append([round(t,3),'air',n,round(d,3),g])
        rv=np.random.default_rng(int(t*12044)+n)
        secs=clock(d)
        f=440.*2.**((n-69)/12.)
        take=np.zeros((len(secs),2),'f')
        for j in range(5):
            theta=rv.uniform(.0,TAU)
            f0=f*2**(rv.uniform(-14.,14.)/1200.)
            p=TAU*f0*secs+.134*np.sin(secs*rv.uniform(24.,32.)+theta)+.312*np.sin(3.74*secs+theta)
            a=np.zeros_like(p)
            for k in range(1,min(16,int(3600/f))):
                form=.103+.93*np.exp(-((f*k-633)/243.)**2)+.41*np.exp(-((f*k-1077)/221.)**2)+.16*bright*np.exp(-((f*k-2451)/431.)**2)
                a+=np.sin(p*k+rv.uniform(.0,TAU))*form/(1.+.312*k)
            take+=stereo(a*(.77+.23*np.cos(secs*5.6+theta)),.42*j-.84)
        self.put(t,fade(take/max(1e-6,velo(take)),.61,.82),g,pan)
    def conclude(self,wet,cut,tail,bass):
        audio=self.mix(wet,cut,tail,bass)
        sf.write(SND/(self.part+'.wav'),audio,S,subtype='FLOAT')
        (SND/(self.part+'.notes.json')).write_text(json.dumps(self.notes,ensure_ascii=False),encoding='utf8')
        print(self.part,len(self.notes),'parts',float(velo(audio)),flush=True)
        return audio
def score():
    sources()
    base,arc,lead,drums,air=(Pit(k)for k in ('Keel','Strings','Brass','Drums','Sparks'))
    rand=np.random.default_rng(471708)
    # A three note signal A / E / D introduced on piano and low natural harmonics.
    base.pad(.03,26,7.31,-22.,att=1.071,rel=.79)
    base.note(.14,'cb',38,7.57,-24.9,att=1.091,rel=1.04,expr=(.56,.73,.62,1.,.86))
    base.note(.99,'vc',45,6.88,-28.3,att=1.291,expr=(.61,.41,.87,.63,1.14))
    arc.note(2.47,'vla',53,5.22,-31.,att=1.46,expr=(.31,.64,1.2,.83))
    arc.note(3.82,'vn',64,3.82,-34.3,att=.986)
    for t,n,d,g in [(1.071,57,3.47,-31.2),(3.242,64,3.1,-29.54),(4.81,62,4.21,-30.4),(6.57,45,2.53,-27.41)]:
        air.note(t,'pno',n,d,g,pan=-.26)
        if n>60:air.bell(t+.041,440.*2**((n+12-69)/12.),g-12.,d,pan=.36)
    # A change of pulse at the road bridge. One complete release every eight steps.
    approach=[(38,45,53,64),(34,41,50,62),(31,38,53,65),(36,43,52,67),
              (38,45,53,69),(34,41,53,70),(31,38,55,69),(33,40,52,67)]
    step=1.81875
    for j,(root,fifth,inner,top)in enumerate(approach):
        pos=7.29+step*j
        boost=-2.8+j*.74
        limit=21.864-pos
        def d(dur):return min(dur,limit)
        base.note(pos,'cb',root,d(step+.41),-25.+boost,att=.178,rel=.397,cents=-4.)
        base.note(pos+.032,'vc',fifth,d(step+.23),-26.37+boost,att=.204,rel=.44,pan=.255)
        fundamental=root if root<33 else root-12
        base.pad(pos,fundamental,d(step+.33),-20.78+boost*.57,att=.125,rel=.427)
        arc.note(pos+.02,'vla',inner,d(step+.37),-29.8+boost,att=.367,expr=(.72,1.08,.73,1.13,.77))
        arc.note(pos+.051,'vn',top,d(step+.261),-30.76+boost,att=.472,cents=1.8)
        if j>=2:
            lead.note(pos+.013,'horn',fifth+12,d(step+.44),-31.1+boost,att=.181,rel=.682,cents=1.8,pan=-.385)
            lead.note(pos+.025,'tuba',root,d(step+.448),-31.42+boost,att=.184,rel=.728,pan=.099)
        for i in ([0,3,6] if j<2 else [0,2,3,5,6]if j<5 else [0,1,2,3,4,5,6,7]):
            t=pos+i*step*.125
            level=-30.6+boost+(.0 if i not in [0,3,6]else 2.85)+rand.uniform(-.77,.58)
            root2=[root,fifth,root+12,fifth,root,fifth,root+12,inner][i]
            base.note(t+.004,'spic',root2,.296,level,att=.011,rel=.11,cents=rand.uniform(-6.,6.))
            if j>=3:
                arc.note(t+.017,'vst',[inner,top,inner,top,top+12,inner,top,inner][i],.271,level-4.07,att=.011,rel=.109)
            if i in [0,3,6] and (i==0 or j>3):
                drums.hit(t,'bdr'+str((j+i)%3),level+1.867 if i==0 else level-1.31,.74+(i+j)%5*.094,pan=-.125 if i==3 else .21,trim=.923)
                drums.beat(t,.891,110.,48.+(j%3)*3.62,level+5.6,k=.082,dec=.34,atk=.006,harm=.47)
        if j in (2,4,5,6):
            air.note(pos+.006,'hrp',top,1.58,-33.22+boost,pan=.42)
            air.note(pos+.239,'pno',inner+12,2.11,-34.2+boost,pan=.035)
    drums.hit(20.93,'bdr3',-21.8,1.003,pan=.28,trim=.924)
    for j in range(9):
        t=15.04+j*.184
        n=(50,53,57,62,65,69,72,74,77)[j]
        air.note(t+.133,'hrp',n,1.368,-31.+j*.3,pan=-.59+j*.148)
    # Almost all the air leaves the image before the long exhale.
    air.note(22.02,'pno',69,3.24,-29.42,pan=-.142)
    air.note(22.111,'gl',81,2.77,-38.61,pan=.291)
    arc.note(22.401,'vn',69,3.,-28.11,att=1.48,expr=(.41,.93,.61))
    arc.note(22.23,'vc',53,2.74,-30.34,att=1.17)
    # 90 BPM, new metre above the cloud deck. One long bow across each chord.
    ch=[(29,36,45,53,60,69),(34,41,50,53,62,70),(38,45,53,57,65,72),
        (36,43,52,55,64,67),(31,38,50,55,62,70),(33,40,49,52,61,69),(38,45,54,57,62,69)]
    bar=8./3.
    for j,(root,fifth,third,mid,hi,up)in enumerate(ch):
        z=23.58+bar*j
        boost=[-.49,1.1,2.,2.01,.76,.2,-1.51][j]
        d=3.71 if j==6 else 3.18
        base.note(z,'cb',root,d,-21.08+boost,att=.31,rel=.76,expr=(.76,1.,.94,.63,.82,.51))
        base.note(z+.106,'vc',third,d-.065,-24.37+boost,att=.47,rel=.86,pan=.214)
        base.pad(z+.062,root if root<33 else root-12,d,-20.05+boost,att=.298,rel=.77)
        for i,(instr,n,g,p)in enumerate([('vc',fifth,-26.,.314),('vla',mid,-26.33,-.086),('vn',hi,-26.53,-.39),('vn',up,-27.3,.314)]):
            arc.note(z+.017*i,instr,n,d,g+boost,att=.523 if j else .729,rel=.618,cents=3.55 if i==3 else -2.11,pan=p,expr=(.62,.93,1.11,.92,.87))
        lead.note(z+.038,'tuba',root,d-.02,-26.118+boost,att=.27,rel=.779,pan=.12)
        lead.note(z+.059,'horn',third,d+.076,-25.65+boost,att=.239,rel=.78,pan=-.35,expr=(.66,.83,1.07,.72,.86))
        lead.note(z+.078,'horn',fifth+12,d-.016,-26.63+boost,att=.38,rel=.781,cents=4.19,pan=.33)
        for dwell in range(2):
            air.vowel(z+.068+.052*dwell,(mid,hi)[dwell],d,-27.6+boost-.95*dwell,(-.21,.21)[dwell])
        if j<6:
            for ix in range(8):
                n=[third,mid,hi,up,hi,up,hi,mid][ix]
                g=(-31.08 if ix in [0,3,6] else -34.4)+boost
                arc.note(z+.174+ix/3.,'vst',n,.407,g,att=.012,rel=.193,pan=-.27)
                if ix in [0,2,3,6]:
                    air.note(z+.181+ix/3.,'hrp',n+.0,1.273,g+1.,pan=.431)
            for ix in ([0,3,6]if j in (0,1,2,4)else[0,5]):
                t=z+.137+ix/3.
                g=-20.8+boost if ix==0 else -26.84+boost
                drums.hit(t,'bdr'+str((j+ix)%3),g,.601+.117*(ix%5),pan=.24*math.cos(j+ix),trim=1.68)
                drums.beat(t,1.28,124.,46.25,g+2.86,k=.069,dec=.387,atk=.019,harm=.43)
    # Solo horn / violin response, resolving the A-E-D call into D major.
    phrase=[(23.68,57,1.16),(24.76,60,1.73),(26.32,65,1.28),(27.27,62,1.62),(28.766,64,.81),
      (29.407,65,1.94),(31.223,67,2.93),(33.84,65,.93),(34.56,62,1.38),(35.697,58,1.2),
      (36.77,57,1.02),(37.55,64,1.532),(38.884,61,.99),(39.741,62,3.43)]
    for j,(t,n,d)in enumerate(phrase):
        g=-20.37+(1.74 if 1<=j<=8 else .0)
        lead.note(t,'horn',n,d+.093,g,att=.11,rel=min(.31,d*.279),pan=-.174,expr=(.77,1.1,.942,.796))
        arc.note(t+.034,'vn',n+12,d+.053,g-4.23,att=.152,rel=min(.343,d*.372),pan=.154,cents=-3.)
        if j in (2,6,9,11,13):
            air.note(t+.067,'gl',n+12,1.986,-31.34,pan=.32)
    for dt,n,g in [(0.,50,-24.6),(.053,57,-26.9),(.57,66,-27.49),(1.277,69,-30.3),(1.891,76,-31.45),(2.41,74,-32.2)]:
        air.note(39.456+dt,'pno',n,4.14-dt,g,pan=-.14)
    tracks=[base.conclude(.17,6190,2.89,26.),arc.conclude(.32,13700,3.73,111.),lead.conclude(.344,10600,3.84,64.),
            drums.conclude(.255,9070,3.,31.),air.conclude(.371,15260,4.6,127.)]
    t=clock(44.)
    rest=1.-.89*ramp(t,21.31,21.925)*(1.-ramp(t,22.48,23.616))
    clearing=1.-.489*ramp(t,39.96,41.42)
    music=sum(m*db(g)for m,g in zip(tracks,[-.51,.321,1.01,-.44,.72]))
    x=fade(music*rest[:,None]*clearing[:,None],.1,2.031)
    sf.write(SND/'Orchestral.wav',x,S,subtype='FLOAT')
    print('music',x.shape,flush=True)
if __name__=='__main__':score()
