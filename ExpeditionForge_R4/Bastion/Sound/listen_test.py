"""Offline integrity, seam and headroom checks over the delivered soundbank and event schedule."""
from carrier import *
from preview import Scene,cue
import itertools
def measure(m):
    file=destination(m['key'])
    i=sf.info(str(file));a=received(m['key'])
    assert i.channels==m['channels'] and i.samplerate==48000 and i.subtype=='PCM_16'
    assert i.frames==m['frames'] and abs(i.duration-m['seconds'])<.00001
    assert m['sha256']==hexsum(file)
    wide=np.abs(a)
    env0=np.max(wide,axis=1) if a.ndim==2 else wide
    ids=np.flatnonzero(env0>peak(a)*amp(-30.))
    active_ms=round(ids[0]/48,2)if ids.size else None
    fold=dbnum(rms(mono(a))/max(1e-8,rms(a)))
    y=mono(a)
    row=dict(key=m['key'],checked_format=True,trigger30_ms=active_ms,
             true_peak_dbtp=dbnum(truepeak(a)),rms35_dbfs=dbnum(maxrms(a)),
             crest35_db=round(float(db(peak(a)/maxrms(a))),3),
             mono_change_db=fold,clipped=int(np.count_nonzero(wide>=32767/32768)),
             mean_abs=float(np.max(np.abs(np.mean(a,axis=0)))))
    if m['loop']:
        window=np.concatenate([a[-N(.35):],a[:N(.35)]])
        slopes=np.diff(window,axis=0)
        row['seam_p99']=dbnum(np.percentile(np.abs(slopes),99))
        row['seam_dbfs']=dbnum(peak(a[0]-a[-1]))
        row['seam_db_over']=round(row['seam_dbfs']-row['seam_p99'],4)
        row['edge_db_diff']=round(dbnum(rms(a[:N(.1)]))-dbnum(rms(a[-N(.1):])),2)
        assert row['seam_db_over']<3.,(m['key'],row)
    else:
        assert peak(a[:1])<.0002 and peak(a[-1:])<.0002
    assert row['clipped']==0 and row['true_peak_dbtp']<-.95 and fold>=-3.2,(m['key'],row)
    if m['key']=='Charge':assert len(a)==33600
    if m['key'].startswith('Fire'):assert active_ms<5.
    return row
def stress():
    # A pessimistic zero-bus-attenuation sum at 48 kHz. The scene is held constant to isolate timing.
    n=0;maximum=-200;worst=None;tp=-200;tp_case=None
    expected_transport=-3.
    t0=.8;born=Scene(3.25)
    for k in ['FriendBed','HostileBed']:born.play(k,.001,loop=3.20)
    born.play('ServoBed',.00,.92,loop=3.21)
    born.play('!FightBed',.0,.481,loop=3.23)
    born.play('!Pressure',.0,1.,loop=3.21)
    born.play('Friend1',.8,1.,-.4)
    born.play('Hostile2',.802,1.,.74)
    born.play('!FlyV',.817,1.)
    for j,delay,dialogue in itertools.product((1,2,3),(.21,.277,.344,.422,.503,.571,.676,.74),(False,True)):
        b=Scene(3.25)
        if dialogue:b.say('!VoiceHeavyOpen',.008)
        b.salvo(j,t0,delay,True)
        y=b.mix()+born.mix()
        near=dbnum(peak(y))
        n+=1
        metered=dbnum(truepeak(y))
        if metered>tp:tp=metered;tp_case=(j,delay,dialogue)
        if near>maximum:
            maximum=near;worst=(j,delay,dialogue);buffer=y.copy()
    # Keep both worst sample and intersample cases even if the maxima fall in different trials.
    true=dbnum(truepeak(buffer))
    return dict(trials=n,worst_gain_before_device_dbfs=maximum,
                worst_case=dict(fire=worst[0],delay=worst[1],dialogue=worst[2]),
                measured_true_peak_worst_case=true,device_model_db=expected_transport,
                max_true_peak=tp,true_peak_case=dict(fire=tp_case[0],delay=tp_case[1],dialogue=tp_case[2]),
                expected_device_peak=round(tp+expected_transport,4),without_limiter=True)
def energy():
    out={}
    for k,origin in [('Fire1',0.),('Fire2',0.),('Fire3',0.),('Heavy',.35),('01/Heavy',.393)]:
        y=received(k) if '/'not in k else sf.read(str(ROOT/'Alternates/01/S_BS_Heavy.wav'))[0]
        low=band(mono(y)[N(origin):],32,150,4)
        marks=[]
        for a,b in [(0.,.08),(.08,.2),(.2,.42),(.42,.79),(.79,1.2),(1.2,1.7),(1.7,2.2),(2.2,2.7),(2.7,3.4)]:
            if len(low)<N(b):break
            marks.append(dict(begin=a,end=b,rms_dbfs=dbnum(rms(low[N(a):N(b)]))))
        out[k]=marks
    return out
def run():
    rows=[measure(c) for c in load_json(ROOT/'Cues.json')+load_json(ROOT/'RadioCues.json')]
    print('file count',len(rows),'max TP',max(x['true_peak_dbtp']for x in rows),flush=True)
    print('loops',[(x['key'],x['seam_db_over']) for x in rows if 'seam_db_over' in x],flush=True)
    box=stress()
    assert box['max_true_peak']<-.31,box
    g=energy()
    print('stress',box,flush=True)
    print('LF',(g['Heavy'][5],g['01/Heavy'][5]),flush=True)
    store_json(ROOT/'Audit.json',dict(files=rows,stress=box,structure_32_150hz=g))
if __name__=='__main__':run()

