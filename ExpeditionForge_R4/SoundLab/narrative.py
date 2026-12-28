"""Theatrical and game dubbing master for the original 1342 frame cut.
Only field recordings, our original score and game, and our local synthetic actors are used.
Dialogue, music and effects prints share gain curves. No new dialogue inside the UE reels.
"""
from bench import *
from cast import reels,matrix
from ordnance import p
from gallery import rt
from pathlib import Path
from schedule import reel_names
import argparse,copy
CACHE=D/'Cache/Reels'
LIVE=D/'Audio'
JSON='utf8'
SCORES={11:'Call',21:'Alarm',31:'Petal',71:'Ignite',72:'Departure'}
LINE_DIR={}
STATUS=json.loads((D/'Dialogue.json').read_text(JSON))
assert all(row['ready']for row in STATUS.values())
FIELDS={11:'WhiteoutBed HaulerBed Wipe Hiss',
        21:'SuitFold SuitKnock Latch Impulse Hiss Start Land D17Stamp',
        31:'Free',71:'SuitFold SuitKnock Latch Ratchet Land Impulse Hiss',72:''}
def register(k):
    q=D/'Index/Delivered'/(k+'.json')
    t=json.loads(q.read_text(JSON))
    f=S/t['file']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==t['sha256'],k
    CURRENT.update(t['sources'])
    return f
def ref(k,r=1,lo=32,hi=12760):
    x,s=sf.read(str(register(k)))
    assert s==SR
    return band(pitch(x,r),lo,hi)
def spot(m,x,t,g,pos=0,roomtype='bay',send=-12.3):
    m.add(x,t,g,pos)
    if roomtype:
        y=room(x,roomtype,int(1000*t),.97)
        m.add(y,t+.003,g+send,-.32*pos)
def setting(d,perspective):
    """Foley around the original camera cues. Placement is the arrival time at the listener."""
    m=Bus(d)
    if perspective==11:
        # Earth terminator to rising sunlight. The audience hears the score only,
        # then the radio cue anticipates a hard perspective cut into the wind at frame 232.
        x=fade(rt(3225,40.3,4.46,.683,39,270),1.174,2.13)
        m.add(x,3.703,-32.1,.071)
        sweep=fade(layer(146,9.45,1.071,153,6780,1.6,.48,t=21.54),.211,.74)
        pos=np.interp(np.arange(len(sweep))/SR,[0,1.32,5.244,9.3],[-.54,.293,-.46,.64])
        m.add(width(sweep,.91),9.24,-23.067,pos)
        hum=fade(rt(1443,14.43,9.57,.86,38,759),.147,.73)
        m.add(hum,9.571,-21.7,.053)
        x=fade(rt(1146,16.314,5.17,.738,38,1820),.431,.784)
        m.add(x,13.972,-18.75,-.28)
        # Pressure release, frame 394. The wind continues beyond the last spoken word.
        spot(m,p(1490,0,.832,.961,119,7010),16.398,-16.5,.26,'snow',-12.6)
        m.add(fade(rt(155,12.41,3.2,.996,352,6100),1.071,.846),15.3,-31.75,-.51)
        m.add(p(2206,0,.324,.916,175,5420),17.867,-29.3,-.62)
    elif perspective==21:
        # Glove pressure, suspension settling and the timed case landing at frame 502.
        m.add(fade(rt(3598,30.465,d,.766,36,777),.05,.183),0,-31.5)
        m.add(fade(rt(709,.541,2.477,.584,68,2877),.215,.338),.159,-24.2,.153)
        m.add(p(1104,1,.387,.803,328,5210),.399,-23.6,-.256)
        m.add(p(1133,0,.741,.791,109,3074),1.294,-27.6,.33)
        spot(m,p(53,0,.534,.464,56,2602),2.138,-15.57,.19,'cargo',-7.74)
        m.add(pulse(.43,53.,54.,.016,.133,.001,.04,.221),2.143,-11.3,.06)
        spot(m,p(359,0,.372,.712,183,6812),2.218,-22.1,-.27,'cargo')
        m.add(p(1104,2,.49,1.146,205,5700),2.541,-24.4,-.38)
        # Faint burst from behind a closed door. There is no visible muzzle at these cuts.
        # Perspective turns from the lifting crossbar to an approaching visor.
        servo=fade(ref('GateMotor',1.387,113,4920)[:N(1.155)],.012,.153)
        spot(m,servo,3.427,-14.23,-.2,'bay',-9.93)
        spot(m,ref('GateLatch',1.013,152,5050),4.448,-21.7,.23,'bay')
        for i,t in enumerate([2.812,2.94,3.075,3.754,3.86,3.965,5.517,5.618]):
            x=ref('RaiderD'+str(1+i%2),.874+(i%3)*.018,84,2540 if i<3 else 1820)
            if i<3:
                z=ref('IonD'+str(1+i),.927+i*.012,69,3420)
                m.add(z,t,-14.21+i*.292,-.463)
                m.add(pulse(.187,87.,64.,.021,.046,.001,.31,.12),t,-20.48,-.392)
            spot(m,x,t,(-14.21 if i<3 else -16.07)-(i%3)*1.12,-.46 if i<6 else .43,'bay',-7.9)
        spot(m,p(1806,0,.927,.729,44,756),3.827,-15.18,-.52,'bay',-8.12)
        # Chest rig contacts in the near pass, from right to left.
        m.add(ref('SuitKnock',.888,92,7030),5.796,-25.7,.52)
        x=fade(rt(1104,2.25,.482,.85,89,5910),.059,.184)
        m.add(x,6.483,-28.3,.031)
        x=fade(ref('SuitFold',.701,71,4932),.046,.069)
        m.add(x,7.089,-14.11,np.linspace(.33,-.79,len(x)))
        m.add(p(575,0,.384,.87,169,6830),7.287,-25.6,-.61)
        y=band(ref('RaiderDOff',.832),84,2940)
        spot(m,y,8.05,-17.53,-.283,'bay',-7.)
    elif perspective==31:
        # Quiet cabin heard across a hard picture cut. No "magic" chimes attached to the flower.
        m.add(fade(rt(2435,.78,d,.846,61,1130),.263,.724),0,-31.8)
        x=fade(rt(13,2.381,.588,.686,773,8650),.022,.268)
        m.add(x,.624,-39.4,-.271)
        m.add(fade(rt(2195,7.608,1.938,.992,178,3810),.326,.443),1.907,-31.91,.17)
        y=fade(rt(1714,9.59,d,.748,57,247),.476,.684)
        m.add(y,0,-37.39)
    elif perspective==71:
        # Physical grips and the two-stage latch under the hand, then a cut to the machine.
        m.add(fade(rt(2435,5.54,5.2,.922,48,415),.267,.533),0,-26.1)
        m.add(p(13,1,.447,.802,236,4700),.215,-24.29,-.37)
        spot(m,p(3062,0,.127,1.024,121,6970),1.111,-18.474,.159,'cab')
        m.add(p(1824,1,.316,.845,77,6200),1.484,-24.818,.272)
        m.add(p(1824,2,.378,.716,101,5320),1.978,-21.731,.32)
        spot(m,p(1092,1,.293,.743,123,7050),2.481,-18.213,.19,'cargo',-11.5)
        m.add(p(13,0,.52,.845,355,5450),3.685,-21.79,.352)
        spot(m,p(3061,0,.441,.872,72,4440),4.287,-17.2,.303,'cargo')
        # The induction bank comes online in sequence.
        z=fade(rt(3224,33.657,4.384,1.214,39,1160),.543,1.134)
        m.add(mono(z),4.278,-16.01,np.linspace(.364,-.411,len(z)))
        m.add(fade(rt(1487,2.146,3.741,.551,42,689),.277,.402),4.356,-17.11,.07)
        for i,t in enumerate([4.784,5.288,5.811]):
            sw=p(1092,i,.298,.713+i*.044,81,5444)
            spot(m,sw,t,-16.9+i*.67,.52-i*.44,'shaft',-8.4)
        # C02 starts 7.583 seconds in darkness. First blue light is just before 8.7s.
        x=fade(rt(1486,.581,1.729,.773,120,4421)[::-1],.819,.043)
        m.add(x,6.872,-22.2)
        impact=p(1807,0,.45,.551,51,4820)
        spot(m,impact,8.656,-12.23,.028,'shaft',-10.7)
        y=fade(rt(146,6.187,d-8.663,.38,41,3243),.056,.53)
        m.add(y,8.663,-13.371,-.041)
        x=fade(rt(1032,4.519,d-8.665,.582,33,461),.108,.474)
        m.add(x,8.665,-13.67,.073)
        # These are replies at the remote engines. Their open-air attack follows the primary.
        for i,t in enumerate([9.611,10.185,10.531]):
            shot=p(1806,0,1.064,.553+i*.048,39,1195)
            spot(m,shot,t,[-18.4,-17.84,-18.26][i],[.56,-.617,.34][i],'snow',-9.)
    else:
        # Cut to space. The structure falls out of the mix, leaving the score.
        x=fade(rt(3224,11.31,5.71,.483,38,366),.051,3.47)
        m.add(x,0,-23.8,-.06)
        y=fade(rt(1714,33.673,4.3,.567,53,202),.089,2.83)
        m.add(y,0,-27.45,.13)
    return m.shape(.002,.051,30,12647)


def bars(x):
    return dict(LUFS=round(loudness(x),3)if rms(x)>1e-7 else None,
        peak_dBFS=round(float(db(peak(x))),3),rms=round(float(db(rms(x))),3))
def diag(x):
    return dict(**bars(x),true_peak_dBTP=round(float(db(truepeak(x))),3),
                correlation=round(float(np.corrcoef(x.T)[0,1]),5),frames=len(x))
def charge(data,ceiling=-2.04):
    """Sparse linked peak protection which is exported with all stems."""
    u=np.max(np.abs(data),axis=1)
    n=N(.004)
    hold=ndi.maximum_filter1d(u,n*2+1,mode='nearest')
    diff=np.maximum(0,db(hold)-ceiling)
    r=np.arange(len(u))*(6./N(.087))
    shape=np.maximum.accumulate(diff+r)-r
    shape=ndi.uniform_filter1d(shape,n,mode='nearest')
    return amp(-shape)
def speech(d,code):
    """The earliest 100 ms of the radio cue carries the open switch, never a cut consonant."""
    b=Bus(d)
    stamps=[]
    for k,s in STATUS.items():
        if s['reel']!=code:continue
        f=LINE_DIR.get(k,LIVE/'Dialogue'/(k+'.wav'))
        meta=json.loads(f.with_suffix('.json').read_text(JSON))
        x,sr=sf.read(str(f));assert sr==SR and len(x)==s['frames']
        CURRENT.update(meta['files'])
        start,end=s['sync']
        assert len(x)+N(start)<=N(end)
        gain={'Sun':-1.5,'Home':-1.5,'Radio':-1.49,'Carry':-1.91,
              'Unload':-.4,'Attack':.18,'Burn':.0}[k]
        b.mix(x,start,gain)
        stamps.append(dict(key=k,speaker=s['speaker'],text=s['text'],in_frame48=N(start),
                       out_frame48=N(start)+len(x),seconds=len(x)/SR,gain_dB=gain))
    return b.y,stamps
def envelope(vo):
    """Broadband sidechain, held through short breaks, plus a dynamic midrange pocket."""
    track=np.mean(vo*vo,axis=1)
    # 36ms detector, 59ms lead, 160ms hold, 73ms smoothing.
    track=ndi.uniform_filter1d(track,N(.036),mode='constant')
    speech=np.clip((10.*np.log10(track+1e-12)+46.)/20.,0.,1.)
    hold=ndi.maximum_filter1d(speech,N(.219),origin=N(.0504),mode='constant')
    return ndi.uniform_filter1d(hold,N(.073),mode='constant')
def duck(x,power,flat,pocket):
    center=sig.sosfiltfilt(sig.butter(2,[680,4320],fs=SR,btype='bandpass',output='sos'),x,axis=0)
    return env(x+env(center,amp(-pocket*power)-1.),amp(-flat*power))
def loadprint(q,label):
    x,s=sf.read(str(CACHE/f'{q}_{label}.wav'))
    assert s==SR and x.ndim==2
    return x
def assemble(q):
    """The 710 and 720 versions have unique picture lengths and separate orchestrations."""
    code=q//10 if q>100 else q
    film=q>100
    d=reels[code][1]/24 if film else reels[code][2]
    assert N(d)>0
    reset()
    for k in FIELDS[code].split():register(k)
    m,b=loadprint(q,'Score'),loadprint(q,'Foley')
    assert len(m)==len(b)==N(d)
    v,stamps=speech(d,code)
    f=setting(d,code)
    tag=code
    amps={11:(-.16,.23,.36),21:(-3.58,-.51,-1.85),
          31:(4.94,3.67,-2.91),71:(-.91,-1.3,-1.59),72:(0.,.1,.26)}[tag]
    m=amp(amps[0])*m
    b=amp(amps[1])*b+amp(amps[2])*f
    m=width(eq(m,(198,-.85),(2890,-.64),(5765,-.88)),1.102)
    b=width(eq(b,(46,.378),(208,-.611),(4830,-.51)),.974)
    if code in (11,21,71):
        u=envelope(v)
        m=duck(m,u,2.32 if code==11 else 3.36,2.86 if code==11 else 3.14)
        b=duck(b,u,1.368 if code==11 else 1.77,2.278 if code==11 else 2.91)
    if code==11:
        # As the receiver clicks in, orchestral foreground gives way to head wind and tyre noise.
        m=ramp(m,[(0,0),(7.59,.93),(9.3,.08),(11.38,-.17),(14.,.16),(18.8,.3)])
    elif code==21:
        m=ramp(m,[(0,1.8),(2.1,2.),(3.59,.14),(5.54,.01),(8.15,.61)])
        b=ramp(b,[(0,1.1),(2.733,1.223),(3.44,.3),(5.241,.1),(8.588,.29)])
    elif code==31:
        b=ramp(b,[(0,.38),(3.52,.38),(3.782,-4.05),(4.4,-4.93)])
        m=ramp(m,[(0,-1.28),(.38,-.18),(1.99,.07),(2.689,-.83),(3.111,-.29),(4.4,.64)])
    elif code==71:
        # Exchange the handle movement for the relay bank, leave 7.58...8.65s almost hollow.
        b=ramp(b,[(0,-4.54),(.268,-.33),(1.96,.67),(2.468,-2.18),(2.575,-2.31),(2.63,-.34),(2.797,.93),(4.665,.01),(6.811,.0),(7.786,-3.17),
                   (8.495,-4.86),(8.629,.24),(9.37,-.269),(11.668,-.821)])
        m=ramp(m,[(0,.17),(3.78,.53),(7.81,-1.0),(8.616,-.64),(9.18,.381),(11.661,.35)])
    elif code==72:
        # Let the low cloud layer give way to the distant horn rather than an explosion in space.
        b=ramp(b,[(0,1.42),(1.48,.18),(3.7,-1.603),(6.04,-5.04),(8.,-13.8)])
    threshold={11:.241,21:.104,31:.343,71:(.128 if film else .211),72:1.126}[tag]
    if code==72:
        alt=room(m,'shaft',2414,.896)[:len(m)]
        alt=ramp(alt,[(0,-22.),(d*.79,-19.),(d-.8,-14.8),(d,-12.3)])
        m=m+alt
        m=ramp(m,[(0,.0),(d-1.685,.09),(d-.7,-2.97),(d,-6.61)])
    marks={'Dialogue':v,'Music':m,'Effects':b}
    for k,x in marks.items():
        if k=='Dialogue':continue
        marks[k]=fade(band(x,28,16500,2),.0167,threshold)
    return marks,dict(code=q,part=code,label=SCORES[code],frames=N(d),sources=info(),spoken=stamps)
def finalize(stems,goal,ceiling):
    x=sum(stems.values())
    # The unmastered loudness is matched once per scene, never per word or effect.
    linear=amp(goal-loudness(x))
    multiplier=linear*charge(x*linear,ceiling)
    y=env(x,multiplier)
    residual_gt=float(db(truepeak(y)))-ceiling
    if residual_gt>.075:multiplier=multiplier*amp(-residual_gt)
    y=env(x,multiplier)
    a={k:env(v,multiplier)for k,v in stems.items()}
    assert np.max(np.abs(sum(a.values())-y))<1.e-12
    return a,y,dict(**diag(y),applied_dB=round(float(db(linear)),4),
         max_limiter_dB=round(float(-db(np.min(multiplier/linear))),3),
         stem_levels={k:bars(v)for k,v in a.items()})
def intelligibility(a,md):
    voice=a['Dialogue']
    support=a['Music']+a['Effects']
    v=band(voice,264,4560,2)
    e=band(support,264,4560,2)
    out=[]
    for l in md['spoken']:
        i=l['in_frame48'];j=l['out_frame48']
        count=(j-i)//N(.08)
        level=lambda x:db(np.sqrt(np.mean(np.square(x[i:i+count*N(.08)].reshape(count,-1)),axis=1)))
        d=level(v)
        z=level(e)
        mask=d>max(-41.6,np.max(d)-26.4)
        a=d[mask]-z[mask]
        out.append(dict(key=l['key'],median_dialogue_over_bed_dB=round(float(np.median(a)),2),
                   quiet_decile_speech_over_background_dB=round(float(np.percentile(a,10)),2),
                   opening_dialogue_over_bed_dB=round(float(a[0]),2),speechLU=round(loudness(voice[i:j]),2)))
    return out
def reuse(a,n):
    return {k:fade(exact(v,n),0,.009)for k,v in a.items()}
def stage(target,keys=None,deliver=False):
    data={}
    target.mkdir(exist_ok=True,parents=True)
    if keys is None:keys=[11,21,31,71,72,710,720]
    for q in keys:
        print('mix',q,flush=True)
        stems,context=assemble(q)
        data[q]=context
        if q<100:
            goal={11:-14.93,21:-14.57,31:-23.37,71:-14.16,72:-14.37}[q]
            a,y,rec=finalize(stems,goal,-2.34)
            rec['speech_checks']=intelligibility(a,context)
            context['game']=rec
            s=S if deliver else target/'Stage'
            publish('Reel'+str(q),y,reel_names[q],f'{q//10:02d}','reel',{11:.851,21:.814,31:1.037,71:.816,72:.824}[q],
                    '首句及电台音已包含。播放时抑制环境循环和重复任务口令，切到操作后恢复。',out=s)
        if q in (71,72):continue
        heading=context['part']
        n=2000*reels[heading][1]
        a,y,rec=finalize(reuse(stems,n),{11:-17.19,21:-16.15,31:-24.146,71:-15.68,72:-16.12}[heading],-1.91)
        rec['speech_checks']=intelligibility(a,context)
        context['film']=rec
        print('film',q,rec['LUFS'],rec['true_peak_dBTP'],rec['max_limiter_dB'],flush=True)
        for k,x in a.items():
            temp=target/'Work'/(str(heading)+'_'+k+'.wav')
            temp.parent.mkdir(parents=True,exist_ok=True)
            sf.write(str(temp),x,SR,subtype='FLOAT')
        safe_write(target/'Review'/('Chapter'+str(heading)+'.wav'),y,'PCM_24')
        del a,y
    output=target/'CueMix.json'
    if keys and output.exists():
        older={int(k):v for k,v in json.loads(output.read_text(JSON)).items()}
        data={**older,**data}
    output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',JSON)
    return data


def stamp(t,ass=False):
    rate=100 if ass else 1000
    base=max(0,round(float(t)*rate))
    sec,frac=divmod(base,rate)
    m,sec=divmod(sec,60);h,m=divmod(m,60)
    return f'{h}:{m:02}:{sec:02}.{frac:02}'if ass else f'{h:02}:{m:02}:{sec:02}.{frac:03}'
def subtitles(target,data):
    source=(REF/'Editorial/Narrative.ass').read_text('utf-8-sig')
    header=source.split('Dialogue:',1)[0]
    # Preserve the same framing and font as the prior edition.
    lines=[header.rstrip(),r'Dialogue: 0,0:00:00.20,0:00:03.96,Reel,,0,0,0,,{\fad(350,410)}叙事演出集']
    cues=[]
    for q,context in data.items():
        if 'film'not in context:continue
        offset=reels[context['part']][0]/24
        for p in context['spoken']:
            start=offset+p['in_frame48']/SR
            end=offset+p['out_frame48']/SR
            end+=dict(Sun=0,Home=.043,Radio=.178,Carry=.337,Unload=.13,Attack=.213,Burn=.204)[p['key']]
            if p['key']=='Sun':end=4.025
            if p['key']=='Carry':end=min(end,18.439)
            text=p['text']
            cues.append((start,end,p['speaker']+'　'+text))
            lines.append(f"Dialogue: 0,{stamp(start,True)},{stamp(end,True)},Voice,,0,0,0,,"+r"{\fad(68,107)}"+text)
    path=target/'Narrative.ass'
    path.write_text('\n'.join(lines)+'\n','utf-8-sig')
    cues.extend([(17.50,18.70,'[风雪中，柴油机低鸣]'),(21.256,22.948,'[货箱落地，门外响起连射声]'),
                 (27.503,29.36,'[警报声止，钢琴声响起]'),(35.081,36.435,'[操纵杆回到原位]'),
                 (36.768,39.193,'[几声机件咬合声由右及左]'),(40.545,42.909,'[引擎点火，低鸣转为轰响]'),
                 (44.306,46.759,'[轰鸣渐远，弦乐和圆号接续]'),(53.136,55.671,'[音乐渐弱]')])
    last=0.;vtt=['WEBVTT','']
    for i,(t,stop,line)in enumerate(sorted(cues),1):
        assert t>=last and stop>t and stop<=1342/24,(t,last,stop)
        vtt.extend([str(i),stamp(t)+' --> '+stamp(stop),line,'']);last=stop
    (target/'Narrative.zh-CN.vtt').write_text('\n'.join(vtt)+'\n',JSON)
def combine(target,data):
    """Glue the film trims without retiming a single frame. Keep removable dialogue tracks."""
    folder=target/'Stems';folder.mkdir(exist_ok=True,parents=True)
    n=1342*2000
    total=np.zeros((n,2),dtype=np.float64)
    report=dict(rate=SR,frames=n,fps=24,picture_frames=1342,files={},parts=[],paths='relative to this file')
    for code,(start,shotlen,d) in reels.items():
        report['parts'].append(dict(reel=code,start_frame=start,length=shotlen,start_sample=start*2000,
                                  frames=shotlen*2000,game_seconds=d))
    for name in ('Dialogue','Music','Effects'):
        line=np.zeros((n,2),dtype=np.float64)
        for code,(start,shotlen,d) in reels.items():
            path=target/'Work'/(str(code)+'_'+name+'.wav')
            x,s=sf.read(str(path))
            assert s==SR and len(x)==shotlen*2000,(code,name,s,len(x))
            line[start*2000:(start+shotlen)*2000]=x
        total+=line
        f=folder/f'Narrative_{name}_48.wav'
        safe_write(f,line,'PCM_24')
        report['files'][f.relative_to(target).as_posix()]=dict(**bars(line),sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        del line
    f=target/'Narrative_48.wav'
    safe_write(f,total,'PCM_24')
    final,s=sf.read(str(f));assert s==SR and len(final)==n
    del total
    report['files'][f.name]=dict(**diag(final),sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    err=final.copy()
    for name in ('Dialogue','Music','Effects'):
        x,sr=sf.read(str(folder/f'Narrative_{name}_48.wav'));assert len(x)==n and sr==s
        err-=x
    report['stem_sum_max_error']=float(peak(err))
    assert peak(err)<4.0/8388608
    print('master',report['files'][f.name],report['stem_sum_max_error'],flush=True)
    (target/'Narrative.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',JSON)
    subtitles(target,data)
def command():
    parser=argparse.ArgumentParser()
    parser.add_argument('--version',default='A')
    parser.add_argument('--trial',nargs='*',default=[])
    parser.add_argument('--only',type=int,nargs='*')
    parser.add_argument('--assemble',action='store_true')
    parser.add_argument('--deliver',action='store_true')
    args=parser.parse_args()
    assert args.version.isalnum()
    if args.trial:
        assert not args.deliver
        for k in args.trial:
            f=D/'Tests/Voice/Dialogue'/(k+'.wav')
            STATUS[k]=json.loads(f.with_suffix('.json').read_text(JSON))['line']
            LINE_DIR[k]=f
    target=LIVE if args.deliver else D/'Tests'/('Narrative'+args.version)
    if args.assemble:
        data={int(k):v for k,v in json.loads((target/'CueMix.json').read_text(JSON)).items()}
    else:data=stage(target,args.only,args.deliver)
    if not args.only:combine(target,data)
if __name__=='__main__':command()

