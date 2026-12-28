"""Approximate the actual dry R4 cue timings for intelligibility checks.
Output is a bench simulation for the sound designer. Engine, virtualization and room acoustics
are deliberately not simulated. Volumes are before device attenuation and any mastering gain.
"""
from proof import *
from pathlib import Path
from cast import D,S
import json,sys
fn=D/'Tests/RadioQC'
fn.mkdir(parents=True,exist_ok=True)
book=json.loads((D/'Dialogue.json').read_text('utf8'))
def place(k,alls):
    rec=book[k]
    space=k not in ('Takeover',)
    v0=Bus(5);fire=Bus(5);hit=Bus(5);near=Bus(5);bed=Bus(5)
    v0.mix(sound('Voice'+k,S),.519,db(rec['gain']))
    t=T(5)
    live=np.minimum(np.maximum(0.,t-.519),rec['seconds'])
    g=1.-.498*(1.-np.exp(-11.76*live))*np.exp(-4.471*np.maximum(0.,t-.519-rec['seconds']))
    if space:
        bed.mix(env(sound('FightBed',S)[:len(t)],g),0,db(.131))
        bed.mix(env(sound('Pressure',S)[:len(t)],g),0,db(.142))
        near.mix(pitch(sound('RaiderV1',S),.977),.661,db(.264),-.43)
        near.mix(pitch(sound('RaiderV2',S),.91),1.49,db(.269),.31)
        if k=='WaveOne':
            near.mix(sound('FleetPass',S),.341,db(.235))
            bursts=[(.502,'xoxTx'),(1.804,'oxTxxK')]
        elif k=='HeavyOpen':
            hit.mix(pitch(sound('ShieldBreak',S),.957),.221,db(.564))
            bursts=[(.773,'oHHH'),(1.61,'HHHHHHB')]
        else:
            near.mix(sound('JetBoost',S),.291,db(.41))
            near.mix(sound('MissilePass',S),2.349,db(.263))
            bursts=[(.316,'SSSSS'),(1.434,'xxxxM'),(2.234,'ooxxxM'),(3.582,'xooxxM')]
    else:
        bed.mix(env(sound('RaiderBed',S)[:len(t)],g),0,db(.119))
        near.mix(pitch(sound('RaiderD1',S),.923),.409,db(.228),-.43)
        near.mix(pitch(sound('RaiderD2',S),.992),1.313,db(.309),.49)
        near.mix(sound('HurtD',S),1.642,db(.494))
        bursts=[(.361,'xxTxxK'),(1.402,'ooxTxK')]
    for i,(t0,pattern)in enumerate(bursts):
        a,b,c=burst(False,space,len(pattern),pattern,seed=i+3,src=S,variant=i%3)
        fire.mix(a+c,t0); hit.mix(b,t0)
    return v0.y,fire.y,hit.y,near.y,bed.y,g
def mix(k,stems,voice=1,shots=1,confirm=1,environment=1):
    v,f,h,n,b,g=stems
    local=lambda level:1-(1-g)*(1-level)/.498
    bed=env(f,local(shots))+env(h,local(confirm))+env(n,local(environment))+b
    v=v*voice
    mix=v+bed
    stop=N(.52+book[k]['seconds']+.66)
    v0=band(v,340,4567)
    e0=band(bed,340,4567)
    blocks=lambda x:db(np.sqrt(np.mean(np.square(x.reshape(-1,N(.050),2)),axis=(1,2)))+1e-10)
    dv=blocks(v0);dn=blocks(e0)
    active=dv>np.max(dv)-18.5
    margin=(dv-dn)[active]
    row=dict(voice_gain=round(book[k]['gain']*voice,4),speech_dB=round(loudness(v),3),
         speech_advantage_dB=round(float(np.median(margin)),2),min10_dB=round(float(np.percentile(margin,10)),2),
         active_pct=round(100.*float(np.mean(margin>0.)),1),true_peak=round(float(db(truepeak(mix))),3),
         clips=int(np.sum(np.abs(mix)>=1.)))
    return fade(mix[:stop],.025,.22),row
def printtest():
    modes={'Standard':(1,1,1,1),'Clear':(1.18,.696,.813,.875),'Focus':(1.29,.566,.695,.805),
           'VoiceOnly':(1.36,1,1,1)}
    table={};taped={tag:[]for tag in modes}
    for k in ('Takeover','WaveOne','Heavy','HeavyOpen'):
        parts=place(k,True);table[k]={}
        for name,a in modes.items():
            mix0,row=mix(k,parts,*a)
            table[k][name]=row;taped[name].append(mix0)
            print(k,name,*row.values(),flush=True)
    for tag,x in taped.items():
        safe_write(fn/(tag+'.wav'),np.concatenate(x)*.629)
    (D/'Notes/VoiceAgainstFire.json').write_text(json.dumps(table,ensure_ascii=False,indent=2)+'\n','utf8')
if __name__=='__main__':printtest()
