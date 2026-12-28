"""Sample-accurate game-event previews, not a capture of UE gameplay.
No limiter, per-file normalization, artificial reverb or mastering on the summed bus.
"""
from carrier import *
from functools import lru_cache
bank=load_json(HOME/'SoundBank.json')
@lru_cache(48)
def cue(k):
    if k.startswith('!'):
        m=bank[k[1:]]
        assert hexsum(ASSETS/m['file'])==m['sha256']
    else:
        m=load_json(NOTES/(k+'.json'))
        assert hexsum(destination(k))==m['sha256']
    return m
def pulse_window(d,a,length,attack,release):
    # A short sample ramp emulates dialogue sidechain on dedicated looping components.
    s=np.arange(N(d))
    qi=np.clip((s-N(a-attack))/N(attack),0.,1.)
    qo=np.clip((N(a+length+release)-s)/N(release),0.,1.)
    w=np.minimum(qi,qo)
    return w*w*(3-2*w)
class Scene:
    def __init__(self,d):
        self.bus=Bus(d);self.voices=Bus(d);self.duck=np.zeros(N(d));self.log=[];self.d=d
    def say(self,k,a):
        m=cue(k);x=received(k)
        self.voices.mix(x,a,float(db(m['gain'])))
        self.duck=np.maximum(self.duck,pulse_window(self.d,a,m['seconds'],.049,.208))
        self.log.append([a,k,m['gain'],'speech',m['seconds'],0,1.])
    def play(self,k,a,level0=1.,pos=0.,speed=1.,loop=0.,fin=.053,fout=.116,at=None):
        m=cue(k);y=pitch(received(k),speed) if at is None else at
        if loop:
            n=N(loop);y=np.concatenate([y]*(1+(n//len(y))))[:n]
            y=fade(y,fin,fout)
        gain=level0*m['gain'];limit0=m.get('voice_scale',.58)
        duck=(self.duck[N(a)] if a<self.d else 0.)
        n=min(len(y),len(self.duck)-N(a));assert n>0
        if loop:y=env(y[:n],1.-self.duck[N(a):N(a)+n]*(1.-limit0))
        else:gain*=1.-duck*(1.-limit0)
        self.bus.mix(y,a,float(db(gain)),pos)
        self.log.append([round(a,5),k,round(gain,5),'loop'if loop else 'hit',round(len(y)/SR,5),pos,speed])
    def salvo(self,j,a,contact,final=False):
        assert 1<=j<=3
        self.play('Charge',a-.7)
        self.play('Fire'+str(j),a)
        if contact:
            self.play('Impact'+str((j-1)%2+1),a+contact,.76 if final else 1.)
        if final:self.play('Heavy',a+contact)
        self.play('Cycle',a+.34,.73 if final else 1.)
        if j==3:self.play('Last',a+1.2,.8 if final else 1.)
    def squads(self,end):
        play=self.play
        play('FriendBed',.0,loop=end-.114,fin=.264,fout=1.08)
        play('HostileBed',.0,loop=end,fin=.278,fout=1.18)
        for k,t,p,g in [(1,.12,.46,.68),(2,1.273,.64,1.),(1,2.48,.24,.87),
            (2,3.28,.59,.85),(1,5.734,.32,.92),(1,7.38,.61,.68),(2,9.48,.28,.93),
            (1,10.138,.53,.72),(2,11.098,.44,.78),(1,12.237,.42,.47)]:
            if t<end-.36:play('Hostile'+str(k),t,g,p,.942+.048*k)
        for k,t,p,g in [(1,.548,-.59,1.),(2,1.655,-.33,.83),(1,2.987,-.62,.74),
            (2,4.782,-.4,.56),(1,6.733,-.27,.75),(1,8.057,-.41,1.),
            (2,8.929,-.52,.61),(1,10.426,-.29,.83),(2,11.432,-.65,.7)]:
            if t<end-.36:play('Friend'+str(k),t,g,p,.918+.041*k)
    def mix(self,device=False):
        return fade((self.bus.y+self.voices.y)*(amp(-3.) if device else 1.),.005,.117)
    def print(self,key,device=False):
        x=self.mix(device);tr=dbnum(truepeak(x));assert tr<-.31,tr
        f=DEMOS/(key+'.wav')
        pcm(f,x)
        table(DEMOS/(key+'.csv'),['time','key','linear_gain','role','seconds','pan','pitch'],sorted(self.log))
        recd=dict(name=key,file=f.name,mode='offline-illustration',frames=len(x),seconds=len(x)/SR,
                  LUFS=round(loudness(x),2),dBTP=tr,path_gain_db=-3. if device else 0.,
                  hash=hexsum(f),keys=sorted(set(p[1] for p in self.log)))
        if peak(self.voices.y)>0:
            voice=band(mono(self.voices.y),340,4470)
            others=band(mono(self.bus.y),340,4470)
            bins=[]
            for i in range(0,len(voice)-N(.055),N(.03)):
                seg=slice(i,i+N(.055))
                if dbnum(rms(voice[seg]))> -33.:
                    bins.append(dbnum(rms(voice[seg]))-dbnum(rms(others[seg])))
            recd['speech_minus_others_db_median']=round(float(np.median(bins)),3)
            recd['speech_minus_others_db_p10']=round(float(np.percentile(bins,10)),3)
        store_json(DEMOS/(key+'.json'),recd)
        print(key,'dBTP',tr,'LUFS',recd['LUFS'],'p10 speech',recd.get('speech_minus_others_db_p10'),flush=True)
def turret():
    b=Scene(17.82)
    b.play('Lock',.082)
    b.play('ServoBed',.621,.91,speed=.875,loop=1.114,fin=.16,fout=.23)
    b.play('Charge',1.866,at=fade(received('Charge')[:N(.362)],.001,.037))
    b.play('Abort',2.21)
    for j,t in enumerate([3.98,7.494,11.18]):
        b.salvo(j+1,t,[.34,None,.621][j],j==2)
    b.play('ServoBed',5.415,.76,speed=1.072,loop=1.221,fin=.146,fout=.109)
    b.play('ServoBed',9.42,.83,speed=1.132,loop=1.391,fin=.18,fout=.16)
    b.play('Dry',14.69);b.play('Exit',15.923)
    b.print('01_Turret')
def combat(original=False):
    b=Scene(19.41);play=b.play
    if original:
        b.say('RadioPost',.218)
        b.say('RadioReady',3.12)
        b.say('RadioCount',9.651)
    else:b.say('!VoiceHeavyOpen',3.532)
    b.say('!VoiceClearRescue',14.686)
    b.squads(13.939)
    play('!Pressure',0,loop=19.38,fin=.088,fout=.395)
    play('!FightBed',0,.38,loop=13.924,fin=.245,fout=.93)
    play('!FleetPass',.911,.71,-.05)
    play('!JetBoost',1.683,.64)
    play('!JetOff',2.374,.51)
    play('Lock',2.66)
    play('ServoBed',3.302,.91,speed=.896,loop=1.036,fin=.112,fout=.107)
    play('ServoBed',6.555,.87,speed=1.027,loop=1.081,fin=.122,fout=.093)
    play('ServoBed',9.692,.77,speed=1.16,loop=1.419,fin=.161,fout=.148)
    b.salvo(1,5.02,.562)
    b.salvo(2,8.571,.28)
    b.salvo(3,12.111,.658,True)
    play('Exit',16.852)
    play('!JetBoost',17.713,.846)
    play('!JetOff',18.768,.678)
    b.print('04_Radio' if original else '03_Relay',device=True)
def squadrons():
    b=Scene(13.44);b.squads(13.31);b.print('02_EVA')
def contrast():
    b=Scene(11.92)
    for j,t0 in enumerate((.831,6.771)):
        b.play('Charge',t0-.70)
        b.play('Fire3',t0)
        b.play('Impact2',t0+.458,.76)
        b.play('Cycle',t0+.34,.73)
        b.play('Last',t0+1.2,.8)
        if j==0:
            f=ROOT/'Alternates/01/S_BS_Heavy.wav';a=load_json(ROOT/'Alternates/01/Heavy.json')
            assert a['sha256']==hexsum(f)
            b.bus.mix(sf.read(str(f))[0],t0+.458,float(db(a['gain'])))
            b.log.append([t0+.458,'01/Heavy',a['gain'],'hit',a['seconds'],.0,1.])
        else:b.play('Heavy',t0+.458)
    b.print('05_Reactor_AB')
if __name__=='__main__':
    plan={'station':turret,'eva':squadrons,'baseline':combat,'radio':lambda:combat(True),'ab':contrast}
    for name in (sys.argv[1:]or['station','eva','baseline','ab']):plan[name]()

