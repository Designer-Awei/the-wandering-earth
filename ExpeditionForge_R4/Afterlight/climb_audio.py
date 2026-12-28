"""Ten new seconds of music and effects. Entrance after ignition and exit above the cloud. Film 2."""
from testimony import *
from fieldmix import Scene,usage
OUT=DELIVERY/'B4'
OUT.mkdir(exist_ok=True)
def blend():
    ff=Scene('ClimbFX')
    # The pressure surge resolves into the high guides, the bell and the distant compressor.
    ff.pulse(22.187,37.11,-16.63,1.489)
    ff.sound(3225,21.836,58.,9.361,.48,-25.34,42.,1795.,.94,1.69,pan=(-.41,-.26,.46,.36))
    ff.sound(1806,21.967,.0,2.846,.209,-21.45,38.,1000.,.362,.74)
    ff.sound(2118,22.313,1.387,7.826,.873,-26.46,112.,5501.,1.166,1.88,pan=(.47,-.67,.63))
    ff.sound(709,23.387,.184,6.33,.857,-28.99,101.,2253.,.379,1.211,pan=(-.662,.54))
    ff.wash(22.123,9.86,40.,416.,-23.427,atk=.371,rel=2.86,sway=.29,speed=.176)
    ff.wash(22.517,9.312,241.,2901.,-30.43,atk=1.14,rel=2.1,sway=.562,speed=.137)
    for j in range(58):
        t=22.8+j*.186-.000869*j*j
        pan=.68 if j%2 else -.658
        c=np.clip((t-22.)*.431,.0,1.)*min(1.,(31.29-t)*.47)
        if c<=.001:continue
        ff.beat(t,.158,347.+j*1.196,123.144+j*.367,-38.87+4*(j%4==0)+16*math.log10(c),k=.031,atk=.006,dec=.097,pan=pan,harm=.233)
    # Eight seals cross the lens 0.2 seconds before the car reaches the booster.
    for t,pan,span,power,tone in [(23.22,-.75,1.7,-24.38,.71),(24.499,.34,.98,-20.48,.93),
           (24.937,-.42,1.073,-18.84,.929),(25.656,-.49,.798,-16.05,.624),(25.732,.736,.644,-18.09,.837),
           (26.147,.116,1.01,-20.38,.774),(27.773,-.62,1.387,-24.38,1.51),(28.422,.827,.977,-23.83,.777),
           (30.122,.53,1.248,-27.,1.314),(31.352,-.55,1.843,-29.47,.474),(32.029,.15,.681,-38.99,.617)]:
        ff.stretch(t,span,power,pan,tone)
    for t,k,g,pan in [(25.608,1773,-24.,.568),(25.723,1771,-21.64,-.48),(25.998,1808,-18.93,.12),(28.301,1773,-29.81,-.52)]:
        ff.sound(k,t,.0,1.629,.192 if k==1808 else .376,g,43.,2273.,.073,.39,pan=pan)
    ff.pulse(25.787,49.83,-13.6,1.37)
    ff.pulse(26.107,38.3,-12.371,2.13)
    ff.sound(1806,26.086,.0,2.871,.198,-24.71,46.,1471.,.04,.831,pan=.171)
    ff.sound(1486,26.018,2.711,4.481,.616,-25.27,609.,6580.,.334,2.316,pan=(-.431,.59))
    ff.bell(26.112,657.49,-38.71,2.39,.289)
    ff.pulse(28.573,42.21,-22.89,1.857)
    ff.pulse(31.792,35.61,-25.243,1.23)
    for j in range(3):
        dur=7.772+j*.341;tt=clock(dur)
        f=(71.61+22.833*j)*np.interp(tt,[.0,2.41,3.67,4.23,5.94,dur],[.74,1.05,1.71,.96,1.157,1.96])
        ph=TAU*np.cumsum(f,dtype='d')/S
        data=fade(np.sin(ph)+.28*np.sin(2.2*ph+.81)+.067*np.sin(4.68*ph+.33),1.42,2.15)
        ff.put(22.271+j*.124,data,-29.84-j*.85,-.364+.383*j)
    sfx=ff.conclude(.276,12791.,3.44,24.)
    music=Pit('ClimbScore')
    for j,(root,fifth,inner,lead)in enumerate([(38,45,53,57),(34,41,50,60),(31,38,50,62),(33,40,52,61),(38,45,53,62)]):
        t=[22.22,24.02,25.81,27.77,29.795][j]
        loud=[-.32,.75,.34,2.33,.89][j]
        music.pad(t,root if root<33 else root-12,2.76,-23.48+loud,att=.431,rel=.878)
        for instr,n,g,pan in [('cb',root,-22.33,-.05),('vc',fifth,-26.33,.178),('vla',inner,-27.56,.267),('vn',lead+12,-29.827,-.448)]:
            music.note(t+.049,instr,n,2.728,g+loud,att=.41,rel=.86,pan=pan,expr=(.57,.847,1.,.831,.74))
        music.note(t+.088,'horn',lead,2.309,-22.6+loud,att=.33,rel=.72,pan=-.203)
        if j in (0,1,3):
            music.note(t+.186,'pno',lead+12,2.57,-29.3,pan=.112)
        if j==3 or j==4:music.vowel(t+.103,lead,2.68,-27.69+loud,.265)
        if j<4:
            for i in [0,2,3,5,6]:
                g=.55*(j-2)-32.65+2.41*(i==0)
                music.note(t+i*.2267,'spic',[root,0,fifth,root+12,0,fifth,inner][i],.309,g,att=.006,rel=.163,cents=.62*i-2.)
                if j>=1 and i in [0,3,6]:
                    music.hit(t+i*.2267,'bdr'+str((j+i)%3),g+5.22,.722+.128*(j%2),pan=.157,trim=1.21)
    for dt,n,g in [(0.,69,-31.4),(.27,72,-32.2),(.52,74,-32.63),(.92,77,-33.13)]:
        music.note(28.412+dt,'hrp',n,2.31,g,pan=-.43+.921*dt)
    track=music.conclude(.317,14800.,3.16,26.)
    dbus=track*db(-3.43)+sfx*db(-4.77)
    (BOOTH/'Mount.json').write_text(json.dumps(usage,ensure_ascii=False,indent=2),encoding='utf8')
    return dbus,track
def run():
    original=DELIVERY/'S_PS_Afterlight.wav'
    assert sha(original)==json.loads((BOOTH/'Final.json').read_text(encoding='utf8'))['versions']['Arc']['mix']
    audio=sf.read(original,dtype='float32')[0]
    score=sf.read(SND/'Ash_and_Orbit.wav',dtype='float32')[0]
    bridge,cue=blend()
    t=clock(54.)
    def expanded(front,bars):
        a=np.zeros((sec(54.),2),dtype='f')
        a[:len(audio)]=front
        a*=1.-ramp(t,21.995,22.42)[:,None]
        a[:len(bars)]+=bars*(ramp(t,21.76,22.352)*(1.-ramp(t,30.245,32.237)))[:len(bars),None]
        a[sec(10.):]+=front*ramp(t[sec(10.):],31.924,32.146)[:,None]
        return a
    mix=expanded(audio,bridge)
    old=expanded(score,cue*db(-4.71))
    out=OUT/'S_PS_Afterlight.wav'
    gain=0.
    for j in range(3):
        y,g=peakguard(mix*db(gain),-2.49)
        sf.write(out,y,S,subtype='PCM_16')
        stats=metrics(out)
        if abs(stats['LUFS']+15.5)<.11:break
        gain+=-15.5-stats['LUFS']
    # Avoid punctuation artifacts from hard joins. Check that the line starts after the sled has cleared the second ring.
    insert=TAKES['Arc']+10.
    v1=audio[sec(22.25):sec(32.74),0]
    v2=y[sec(32.25):sec(42.74),0]
    alignment=np.corrcoef(v1,v2)[0,1]
    report={'program':sha(out),'loudness':stats,'voice':sha(READING),'aligned':float(alignment),
        'placement':insert,'highest_reduction':round(float(-20*np.log10(g.min())),3),'gain_db':gain,
        'db_by_second':np.round(10*np.log10(np.mean(y.reshape(54,-1)**2,axis=1)+1e-10),2).tolist()}
    assert stats['dBTP']<-1.97 and alignment>.9997
    sf.write(OUT/'Ash_and_Orbit_54.wav',peakguard(old,-2.71)[0],S,subtype='PCM_24')
    (OUT/'Afterlight_B4.srt').write_text(speechcut(insert),encoding='utf-8-sig')
    (OUT/'Mix.json').write_text(json.dumps(report,indent=1),encoding='utf8')
    print(stats,round(alignment,5),report['db_by_second'][19:35])
if __name__=='__main__':run()
