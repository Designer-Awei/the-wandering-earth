"""Check actual left/right drive and distant-gun energy in a recorded master, apart from game counters."""
from listen import *
from scipy import signal as sp
RATE=probe.RATE
def presence(w):
    return sp.sosfilt(sp.butter(2,345.,fs=RATE,btype='highpass',output='sos'),w,axis=0)
def projected(mic,ref):
    # Fit the same mono source independently to both recorded channels, at a single offset.
    corrs=sp.correlate(ref,mic.mean(axis=1),mode='valid',method='fft')
    power=np.r_[0.,np.cumsum(ref.astype('f8')**2)]
    energy=np.maximum(power[len(mic):]-power[:-len(mic)],1.e-9)
    i=np.argmax(corrs/np.sqrt(energy))
    w=ref[i:i+len(mic)]
    lr=w@mic/energy[i]
    strength=float(corrs[i]/np.sqrt(energy[i]*np.sum(mic.mean(axis=1)**2)))
    return strength,i,lr
def probe_pass(r,stereo,idx,when):
    key='Drive2'if r['pass_leads'][idx]<2 else 'Drive1'
    drive=soxr.resample(signal(key),SR,RATE)
    rows=[]
    for slot,n,t,cm,pan,pitch,volume,active,drift in r['drive_motion']:
        if slot!=idx or not active or not (when[0]<t<when[1]):continue
        obs=stereo[round((t-.026)*RATE):round((t+.026)*RATE)]
        take=[]
        for speed in np.arange(pitch-.054,pitch+.054,.003):
            match=np.interp(np.arange(0.,len(drive)+.077*RATE,speed),np.arange(len(drive)),drive,period=len(drive))
            value,at,gain=projected(obs,presence(match))
            take.append([value,speed,at/RATE*speed,*gain.tolist()])
        corr,speed,phase,l,r0=max(take)
        rows.append([round(v,4)for v in (t,pan,pitch,speed,phase,corr,l,r0)])
    return rows
def probes(tag):
    m,r,x=checked(tag)
    stereo=presence(soxr.resample(x,SR,RATE))
    rows=probe_pass(r,stereo,1,(30.8,33.5))
    k=[row for row in rows if row[5]>.29 and max(row[6:])>.08]
    print('Engine signature time, pan, command, measured pitch, source time, correlation, L, R')
    print(k[::4])
    def side(mul):
        v=[a for a in k if a[1]*mul>.2]
        if len(v)<2:return None
        lr=np.median([a[6:8] for a in v],axis=0)
        return dict(n=len(v),lr=lr.tolist(),right_minus_left_db=float(db(lr[1])-db(lr[0])),
            pitch=float(np.median([a[3]for a in v])))
    table={'Drive2':rows,'approaching':side(1),'receding':side(-1)}
    print(table['approaching'],table['receding'])
    dump(D/'Analysis'/(tag+'-ear.json'),table)
if __name__=='__main__':probes(sys.argv[1])
