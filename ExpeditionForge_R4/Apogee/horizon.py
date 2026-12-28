"""Fourth layer for Perigee. Broad antiphonal brass and a vowel ensemble built from oscillators."""
from bank import *
from perigee import Music,H,L
def registers(note,seconds,seed):
    g=rng(seed);t=T(seconds)
    f=440.*2**((note-69)/12)
    formants=(708.,1186.,2508.)
    choir=np.zeros((len(t),2))
    for j in range(5):
        freq=f*2**((g.uniform(-11,11)+5.3*np.sin(t*g.uniform(27.,34.)+j)+2.1*np.sin(t*4.31+j*.775))/1200)
        p=2*np.pi*np.cumsum(freq)/SR
        wav=np.zeros_like(t)
        for k in range(1,min(15,int(3880/f))+1):
            color=.062+sum(v*np.exp(-((f*k-z)/a)**2)for z,v,a in zip(formants,[1.,.53,.24],[226.,274.,329.]))
            wav+=np.sin(k*p+g.uniform(-3.14,3.14))*color/(1.+.21*k)
        q=fade(wav,g.uniform(.31,.64),g.uniform(.68,.99))*(.72+.22*np.cos(5.71*t+j*2.1))
        choir+=q[:,None]*np.array([.16+j*.21,1.-j*.21])[None,:]
    return level(choir,-.43)
def score():
    s=Music(L+5.21)
    for i,(root,fifth,inner,top) in enumerate(H):
        t=i*3.2;crest=i in (0,4,8,12,14)
        root+=12 if root<32 else 0
        attack=(1.03,1.07,1.,.88,.53,.42)
        s.note(t+.008,'tuba',root,3.14,-23.7 if crest else -26.43,att=.066,rel=.644,expr=attack)
        s.note(t+.014,'horn',root+12,2.91,-24.83,att=.094,rel=.634,expr=attack,cents=-5,pan=.49)
        s.note(t+.034,'horn',fifth+12,2.693,-26.1,att=.146,rel=.733,cents=4.,pan=-.55)
        s.note(t+.051,'vc',fifth,3.36,-26.418,att=.347,rel=.73,expr=(.75,1.,1.13,.596),pan=.21)
        for k,n in enumerate([fifth+12,inner+12,top]):
            s.put(t+.089+.022*k,registers(n,3.686,6652+i*3+k),-23.9-(k==2)*1.43,-.29+.25*k)
        s.note(t+.31,'vn',inner+12,3.29,-29.73,att=.688,rel=.56,expr=(.391,.974,1.,.78,1.27),pan=-.414)
        if i%2==0:
            s.hit(t,'bdr'+str(i//2%4),-22.7,.661,pan=.284,trim=1.43)
            s.beat(t,1.26,107.,46.24,-22.2,k=.118,atk=.012,dec=.521,harm=.44)
            s.note(t+.044,'pno',fifth+12,2.67,-27.2,pan=.47)
            s.note(t+.027,'gl',top+12,2.27,-34.1,pan=-.55)
        else:
            for j in range(3):s.hit(t+1.6+j*.61,'bdr'+str((i+j)%4),-28.+j*1.64,.783+j*.104,pan=(-1)**j*.373,trim=.612)
        # Two-bar call and response with a rising answer at the final cadence.
        spec=[(0,root+12,1.36),(.99,fifth+12,.48),(1.54,top,1.731)] if crest else (
              [(.84,top,1.453),(2.32,fifth+12,.942)] if i%2 else [(1.47,inner,.532),(2.124,fifth+12,1.237)])
        for dt,n,l in spec:
            s.note(t+dt+.012,'horn',n,l,-21.86 if crest else -23.25,att=.098,rel=.207,pan=-.268)
            s.note(t+dt+.026,'horn',n-12,l+.19,-25.855,att=.116,rel=.294,cents=-3.,pan=.281)
            s.note(t+dt+.034,'vn',n+12,l+.092,-29.52,att=.13,rel=.362,pan=.37)
    z=s.mix(.427,9190,3.826,41.)
    x=z[:N(L)].astype('f8');x[:len(z)-len(x)]+=z[len(x):]
    def shape(t):
        t=center_low(t,137.)
        return compress(eq(t,(256,-1.28),(718,-1.19),(1610,-2.124),(3001,-.91)), -17.,1.681,.014,.274)
    y=cycleproc(x,shape,1.5)
    write('Horizon','近地点 · 远地点主题，铜管与合成元音声部',y,-16.28,-3.64,.201,'score',True)
    dump(HERE/'Horizon.notes.json',s.notes)
if __name__=='__main__':score();master()
