"""A/B of the cabin call during very fast trigger input.

This is a timing stress illustration, not a game recording. The manual fixture follows
bs_sfx.py, ps_bastion.py and bastion_pilot.py from 11:02 UTC on 2026-12-17. Per-suit positions,
turn-rate changes, room filtering and the continuously running bed offsets are illustrative.
"""
from preview import *
def ease(a,b,t):
    u=np.clip((t-a)/(b-a),0.,1.);return u*u*(3.-2.*u)
def slack(scene,key,start,stop):
    voice=band(mono(scene.voices.y[N(start):N(stop)]),340,4470)
    others=band(mono(scene.bus.y[N(start):N(stop)]),340,4470)
    bins=[]
    for i in range(0,len(voice)-N(.055),N(.03)):
        seg=slice(i,i+N(.055))
        if dbnum(rms(voice[seg]))> -33.:
            bins.append(dbnum(rms(voice[seg]))-dbnum(rms(others[seg])))
    return dict(name=key,start=start,stop=stop,windows=len(bins),
          p10_db=round(float(np.percentile(bins,10)),2),median_db=round(float(np.median(bins)),2),
          under_db_0=sum(x<0. for x in bins))
def firing(seq,times,both=True,play_dial=True):
    # Build the volume of each layer separately; do not apply our proposed speech duck to shots.
    t=T(seq.d);weight=np.zeros_like(t)
    for launch,contact,hit in times:
        v=t-launch;h=v-contact
        press=np.clip((v+.7)/.7,0.,1.)*.692*(v<0.)
        mflash=(1.-ease(.26,1.28,v))*(v>=0)
        echo=(1.-ease(.15,1.4,h))*(h>=0)
        weight=np.maximum(weight,np.maximum(press,np.maximum(mflash,echo)))
    if both:
        for k,offset,on_rail,duck in [('FriendBed',.744,.74,.932),('HostileBed',.12,.74,.932),
            ('!Pressure',.627,1.,.0),('!FightBed',.87,.051/.131,.926)]:
            raw=received(k)
            yy=np.tile(raw,((2+N(seq.d)//len(raw)),1) if raw.ndim==2 else (2+N(seq.d)//len(raw)))
            seg=yy[N(offset):N(offset)+len(t)]
            cut=seq.d-.19 if k=='!Pressure' else min(times[-1][0]+times[-1][1]+.17,seq.d-.36)
            env0=env(seg,(1.-weight*duck)*(1.-ease(cut-.13,cut+.17,t)))
            seq.play(k,0,on_rail,loop=seq.d,fin=.021,fout=.116,at=env0)
    for j,(fx,delta,hit)in enumerate(times):
        ix=min(3,j+1)
        seq.play('Charge',fx-.70);seq.play('Fire'+str(ix),fx)
        seq.play('Cycle',fx+.34,.886)
        if hit=='hull':
            seq.play('Impact2',fx+delta,speed=1.024)
        else:
            seq.play('Impact1',fx+delta,.692,speed=.937)
            seq.play('Heavy',fx+delta,{'frigate':.821,'shield':.62,'core':1.}[hit],
                     speed=1.018 if hit=='frigate'else 1.)
        if ix==3:seq.play('Last',fx+1.20)
def test_series():
    a=Scene(14.16)
    lock=.4;ready=lock+.50
    fire=lock+1.47
    launches=[(fire,.74,'frigate'),(fire+3.35,.21,'shield'),(fire+6.70,.56,'core')]
    count=launches[1][0]+1.59
    a.say('RadioReady',ready);a.say('RadioCount',count);a.duck[:]=0.
    a.play('Lock',lock)
    for t,p,d,q in [(.28,.57,.54,1),(.63,-.31,.93,2),(1.14,.59,.71,2),(1.42,-.72,.81,1),
                        (2.7,-.6,.9,1),(3.22,.34,.68,1),(3.644,-.51,.74,2),(4.88,.66,.71,2),
                        (5.07,-.61,.85,2),(6.104,-.24,.64,1),(6.76,.58,.81,1),(7.11,-.36,.82,2),(8.05,.69,.77,2)]:
        a.play(('Friend'if p<0. else'Hostile')+str(q),t,d,p,.972+.044*np.sin(t))
    a.play('ServoBed',lock,.064,speed=.761,loop=12.452)
    a.play('ServoBed',3.298,.78,speed=1.176,loop=1.126,fin=.164,fout=.264)
    a.play('ServoBed',6.438,.59,speed=1.092,loop=.92,fin=.248,fout=.232)
    firing(a,launches)
    a.play('Dry',11.598);a.play('Exit',12.852)
    a.print('07_MinInterval',device=True)
    return [slack(a,name,x,x+cue(name)['seconds']) for name,x in [('RadioReady',ready),('RadioCount',count)]]
def compare():
    b=Scene(9.98);measured=[]
    for j,d in enumerate([.5,.03]):
        a=Scene(4.92)
        t=.144;fire=t+1.47;talk=t+d
        a.say('RadioReady',talk);a.duck[:]=0.
        a.play('Lock',t);a.play('ServoBed',t,.064,speed=.761,loop=4.49)
        a.play('Friend1',.79,.826,-.51,.968)
        a.play('Hostile2',1.209,.802,.43,.981)
        firing(a,[(fire,.512,'frigate')])
        report=slack(a,'RadioReady',talk,talk+1.735)
        report['start_after_lock']=d
        report['second_part']=slack(a,'只有三发',talk+.905,talk+1.51)
        measured.append(report)
        shift=5.*j
        b.bus.mix(fade(a.bus.y,.053,.31),shift,0.)
        b.voices.mix(a.voices.y,shift,0.)
        for time,*params in a.log:b.log.append([round(time+shift,5)]+params)
    b.print('06_Ready_AB',device=True)
    return measured
if __name__=='__main__':
    out=dict(mode='offline-illustration',fixture_utc='2026-12-17T11:02Z',
        line_ab=compare(),overlap=test_series())
    print(out)
    store_json(ROOT/'Interlock.json',out)
