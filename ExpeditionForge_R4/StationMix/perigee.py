"""Perigee, original 32 bar 150 BPM D minor cue. The three parts share a sample clock.
The cue closes onto the dominant. Loop carry includes performance and room tails.
"""
from stems import *
sys.path.insert(0,str(B.parent/'ExpeditionForge/Editorial'))
import orchestra as hall
BEAT=.4; BAR=4*BEAT; L=32*BAR
# bass, pedal, inner counterline, top. Pairs of bars.
H=[(38,45,53,64),(38,45,53,62),(34,41,50,65),(36,43,52,67),
   (38,45,53,69),(41,48,57,67),(36,43,52,64),(33,40,52,61),
   (38,45,53,65),(39,46,55,67),(34,41,53,69),(36,43,52,67),
   (31,38,50,65),(34,41,50,62),(38,45,53,64),(33,40,55,61)]
G=rng(9185)
class Music(hall.Mix):
    def __init__(self,s):
        super().__init__(s)
        self.notes=[]
    def note(self,t,name,n,d,g=-26.,**kwargs):
        self.notes.append((round(t,4),name,n,round(d,4),round(g,2)))
        super().note(t,name,n,d,g,**kwargs)
def score():
    # Non-grid accents preserve the recorded front of each bow stroke.
    a,b,c=(Music(L+5.2)for _ in range(3))
    for j in range(32):
        t=j*BAR
        root,fifth,inside,top=H[j//2]
        light=j in (7,15,23,31)
        w=[-2,-1,0,-1,0,-2,1,-1,0,1,1,-1,1,1,2,-1][j//2]
        if j%2==0:
            a.note(t,'cb',root,3.48,-25+w,att=.087,rel=.48,expr=(.93,.81,.63,.97,.96,.53),cents=-3.)
            a.note(t+.021,'vc',fifth,3.22,-29+w,att=.23,rel=.49,expr=(.6,.97,.79,.56,1.1),pan=.21)
            a.note(t+.017,'vla',inside,3.42,-29.2+w,att=.49,rel=.64,expr=(.67,.77,.97,.73,1.1),pan=-.17)
            a.note(t+.033,'vn',top,3.33,-34+w,att=.57,rel=.72,expr=(.61,.71,1.2,.93,.49),pan=-.3,cents=-2.)
            if j%4==0:
                a.note(t,'pno',root+12,1.87,-28+w,att=.005)
                a.note(t+.024,'pno',fifth+12,2.71,-32+w,pan=.32)
            # long contrabass synthesizer, slightly bowed
            d=3.18;f=440.*2**((root-12-69)/12.);u=T(d)
            z=2*np.pi*f*u+.047*np.sin(u*10.6)
            a.put(t,fade(np.tanh(.7*np.sin(z)+.38*np.sin(2*z+.29)+.13*np.sin(4*z+.94)),.083,.239),-24+w)
        divs=(0,3,6) if j%4!=2 else (0,2,5,7)
        for p in divs:
            if light and p>3:continue
            start=t+p*BEAT/2
            n=root if p==0 else (fifth if p in (3,5,7) else root+12)
            v=(-25.3 if p==0 else -28.8)+w+G.uniform(-.9,.9)
            a.note(start+.009,'spic',n,.345,v,att=.006,rel=.139,pan=.15,cents=G.uniform(-4,4))
            # gated analogue secondary pulse, rooted a fifth below the upper strings
            u=T(.306);f=440.*2**((root-69)/12.);ph=2*np.pi*f*u+.013*np.sin(2*np.pi*7*u)
            wave=(.87*np.sin(ph)+.39*np.sin(ph*2)+.19*np.sin(ph*3)+.096*np.sin(ph*5))*np.exp(-u/.099)
            a.put(start,fade(wave,.004,.061),-22.7+w-(p!=0)*3.3)
        if j%4==3:
            a.note(t+1.04,'hrp',top,.68,-35+w,pan=.35)
        # Percussion layer with four independent bass drum articulations.
        for k in ((0,3,6) if j%4==0 else (0,5) if j%4==1 else (0,3,4,6) if j%4==2 else (0,4,7)):
            if light and k>=6:continue
            tt=t+k*.2
            tune=[.82,1.09,.97,1.22][(k+j)%4]
            accent=-21 if k==0 else -27.8
            b.hit(tt,'bdr'+str((k+2*j)%4),accent+w,tune,.12*math.sin(j+k),trim=.91)
            if k==0 or j%4==2:b.put(tt,pulse(.501,56+3*(j%3),70,.024,.104,.002,harm=.23),accent+w+.89)
            if k==0:
                b.put(tt+.014,level(modes(.41,[113.,177.,251.,492.],.071,j),-1.),-24+w,.19*math.cos(j))
        if light:
            for i in range(4 if j==31 else 3):
                b.hit(t+.815+.113*i,'bdr'+str((i+j)%4),-36+i*1.6,1.532-.086*i,.216,trim=.43)
        for p in range(8):
            if light and p>=5:continue
            strong=p in divs
            n=[root+12,fifth+12,inside,root+12,fifth+12,inside+12,fifth+12,root+12][p]
            if j%4==2:n=[fifth+12,root+12,inside,root+12,inside,top,fifth+12,inside][p]
            hit=t+p*.2+.007+G.uniform(-.006,.006)
            b.note(hit,'spic',n,.238,-26.9+w-(not strong)*4.+G.uniform(-.8,.8),att=.004,rel=.073,pan=.269,cents=G.uniform(-3.5,3.5))
            if p%2 and j%4!=0:
                b.note(hit+.016,'vst',inside+12+(12 if j%4==2 and p>5 else 0),.231,-34.8+w,pan=-.39,rel=.087)
            if p%2:
                grain=raw(1133,8.59+(p*7+j)%13*.085,.091,.93+p*.035,1480,7950,.003,.049)
                b.put(hit,level(grain,-.5),-28.7+w+G.uniform(-2,2),.438 if p==3 else -.443)
        # Counterweight of sustained low brass above the drive.
        if j%4 in (0,2):
            c.note(t,'tuba',root,2.16,-24.2+w,att=.096,rel=.662,expr=(1.12,.85,.72,.866,.59))
            c.note(t+.019,'horn',root+12,1.51,-24.8+w,att=.133,rel=.46,expr=(.78,1.12,.92,.52),pan=-.23)
            c.note(t+.046,'horn',fifth+12,1.84,-28+w,att=.185,rel=.43,expr=(.73,1.,.884,.63),pan=.21,cents=-5)
        if j%4 in (1,3):
            c.note(t+.356,'vc',inside,.84,-27.8+w,att=.141,rel=.31,expr=(.47,1.27,.77))
            c.note(t+.74,'vla',fifth+12,1.09,-30+w,att=.22,rel=.28)
        for p in range(8):
            if light and p>3:continue
            c.note(t+p*.2+.009+G.uniform(-.004,.006),'vst',
                    (inside+12 if p%3==0 else [fifth+12,root+24,top,root+24][(p+j)%4]),
                    .189,-30.5+w-(p not in divs)*3,att=.004,rel=.07,pan=-.385,cents=G.uniform(-5.,5.))
    # Opening interval D-A-Bb and a descending answer, then inversion over the last eight bars.
    phrase=[
        (0,62,2.91),(3,57,1.05),(4,58,3.68),(8,60,2.91),(11,58,1.1),(12,55,3.73),
        (16,62,4.1),(20,65,2.6),(23,64,1.05),(24,60,3.1),(27,55,1.),(28,57,2.61),
        (32,57,2.81),(35,62,1.08),(36,63,3.72),(40,62,3.09),(43,57,1.02),(44,60,3.66),
        (48,58,2.79),(51,57,1.06),(52,53,3.8),(56,57,2.68),(59,64,1.03),(60,61,3.67)]
    for start,n,d in phrase:
        t=start*.8;dur=d*.8
        c.note(t,'horn',n,dur,-23.5,att=min(.147,dur*.241),rel=dur*.304,pan=-.12,expr=(.79,.98,1.12,.71))
        c.note(t+.031,'vn',n+12,dur,-30.4,att=min(.227,dur*.28),rel=dur*.32,pan=-.36,cents=-4.3)
        if start%4==0:b.note(t+.18,'vc',n-12,dur-.23,-30.1,att=.16,rel=.31,expr=(.6,1.,1.09,.74))
    for j in (4,8,16,20,24,28,32):
        splash=band(raw(1486,1.6,1.4,.73,1100,8300,.018,.28),1361,7320)
        a.put(j*BAR-1.39,level(fade(splash,.94,.055)),-27.7,.12)
        c.hit(j*BAR-1.29,'bdr3',-32.,.798,.08,trim=1.29,reverse=True)
    chain=used.pop('Sources/BigSoundBank/1133.wav')
    for track,name,title,gain in [(a,'Pulse','近地点 · 低弦与脉冲',.207),(b,'March','近地点 · 机组鼓与分弓',.172),(c,'Crest','近地点 · 圆号与上行弦群',.163)]:
        if name=='March':used['Sources/BigSoundBank/1133.wav']=chain
        print('Rendering',name,len(track.notes),flush=True)
        y=track.mix(.286,10870,3.37,36.)
        x=y[:N(L)].astype('f8');x[:len(y)-len(x)]+=y[len(x):]
        def shape(z):
            z=center_low(z,156.)
            z=eq(z,(314,-1.28),(1481,-1.66),(3105,-1.77),(781,.66))
            return compress(z,-17.5,1.7,.018,.236)
        x=cycleproc(x,shape,1.5)
        emit(name,x,title,-16.4,-3.5,gain,True,'score')
        dump(D/(name+'.notes.json'),track.notes)
    release=Music(7.2)
    for instr,n,v in [('cb',38,-27),('vc',45,-27),('horn',50,-28),('horn',57,-30),('vla',57,-31),('vn',64,-32),('vn',69,-32)]:
        release.note(.052,instr,n,4.78,v,att=.47,rel=1.45,expr=(.61,1.13,.77,.69,.23))
    for t,n in [(.318,62),(1.02,69),(1.389,65),(2.619,64),(3.334,62)]:
        release.note(t,'pno',n,2.84,-27,att=.008,rel=.99)
        release.note(t+.016,'hrp',n,1.7,-31,att=.006,rel=.7,pan=.28)
    emit('ClearSky',fade(release.mix(.38,7450,3.57,54),.174,1.2),'近地点 · 救援信号',-18.5,-4.8,.166,False,'score')
    dump(D/'ClearSky.notes.json',release.notes)
if __name__=='__main__':score()
