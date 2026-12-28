"""SEV-02. Recorded radio traffic and engine pressure follow the in-game clock.
The waves contain the edit, not a synthetic voice or an in-game speech service.
"""
import math
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import butter, sosfiltfilt, sosfilt
from scipy.ndimage import uniform_filter1d
from sev_route import STATIONS
from ride_spec import PLAY_RATE
from sev_recordings import DRY, BANK

# Source, receiver band, active level, stereo position and short room return.
# Leave the mission controller's breathing and transmitter noise in the takes.
RADIO={
    'Launch':(158,4930,.187, .126,.38),
    'Reply': (105,6200,.206,-.156,.14),
    'Track': (195,3910,.148, .14, .32),
    'Accel': (247,4120,.149, .09,.35),
    'Count': (232,4260,.150, .057,.33),
    'Arrive':(176,4350,.131,-.127,.18),
    'Cabin': (162,4790,.137, .123,.42)
}
def band(x,fs,lo,hi,n=3):
    return sosfiltfilt(butter(n,[lo,hi],btype='bandpass',fs=fs,output='sos'),x,axis=0)

def normal(x):
    return x/max(1.e-6,np.sqrt(np.mean(x**2)))

def fade(x,fs,rise,fall):
    x=x.copy()
    i,j=round(fs*rise),round(fs*fall)
    x[:i]*=np.sin(np.linspace(0,math.pi/2,i))**2
    x[-j:]*=np.cos(np.linspace(0,math.pi/2,j))**2
    return x

class Intercom:
    def __init__(self,rate,dry=DRY):
        self.rate=rate
        self.sources={}
        for name,r in BANK['clips'].items():
            fs,x=read(dry/(name+'.wav'))
            if (fs!=rate or x.ndim!=1 or x.dtype!=np.int16 or
                abs(len(x)/fs-(r['out']-r['in']))>.001 or not np.any(x)):
                raise ValueError(f'Invalid recording or stale edits: {name}')
            self.sources[name]=x.astype(float)/32768.
        self.lines={k:self.process(k) for k in RADIO}
        self.gate=normal(band(self.sources['Gate'],rate,540,4310))
        self.key=normal(band(self.sources['PTT'],rate,540,3750))

    def process(self,name):
        lo,hi,level,_,_=RADIO[name]
        fs=self.rate
        y=band(self.sources[name],fs,lo,hi)
        if name=='Count':
            # Separate diffuse (persistent) launch noise from syllable
            # transients with a mild, smoothed spectral gain. The residual roar
            # stays on an open channel. No hard mute in the pauses.
            from scipy.signal import stft,istft
            from scipy.ndimage import gaussian_filter
            _,_,s=stft(y,fs,nperseg=1440,noverlap=1200)
            energy=gaussian_filter(np.abs(s)**2,(1.21,2.2))
            floor=np.quantile(energy,.42,axis=1,keepdims=True)
            keep=.39+.61*np.clip((energy-floor*.86)/(energy+floor*.63+1.e-15),0.,1.)
            _,out=istft(s*gaussian_filter(keep,(1.45,2.75)),fs,nperseg=1440,noverlap=1200)
            y=out[:len(y)]
            y+=.16*band(y,fs,1020,2960)
        if name=='Arrive':
            y-=.23*band(y,fs,1830,2770)
        rms=np.sqrt(np.maximum(1.e-9,uniform_filter1d(y*y,round(fs*.055))))
        ref=max(np.quantile(rms,.78),1.e-6)
        # Soft gain reduction of loud peaks only, with no gate on the voice.
        y*=np.maximum(1.,rms/ref)**(-.47)
        y*=level/max(np.sqrt(np.mean(y[rms>ref*.225]**2)),1.e-6)
        rise,fall={'Count':(.273,.32),'Accel':(.145,.075),'Arrive':(.071,.133),
                   'Cabin':(.046,.082),'Track':(.036,.077)}.get(name,(.014,.027))
        return fade(y,fs,rise,fall).astype('f')

    def speak(self,m,name,p):
        rate=self.rate
        _,_,_,pan,room=RADIO[name]
        y=self.lines[name]
        d=len(y)/rate
        if p<.112 or p+d+.19>m.t[-1]:
            raise ValueError((name,p,d,m.t[-1]))
        # Dip the competing machinery in the speech band, not the sub-bass.
        i=max(0,round((p-.126)*rate)); j=min(len(m.t),round((p+d+.269)*rate))
        u=m.t[i:j]-p
        edge=np.clip((u+.108)/.15,0.,1.)*np.clip((d+.218-u)/.283,0.,1.)
        curve=(edge*edge*(3.-2.*edge))[:,None]
        mask=band(m.a[i:j],rate,350,3840,2)
        m.a[i:j]-=curve*(.343*mask+.048*m.a[i:j])
        m.layer(y,p,1.,pan)
        wall=band(y,rate,261.,3020.,2)
        for delay,gain,side in ((.0087,.224,-.68),(.0139,.176,.75),(.0226,-.11,-.37),(.0384,.071,.46)):
            m.layer(wall,p+delay,room*gain,side)
        # Open/close noise is from the comm-check recording itself. Only
        # the long-range downlink carries the short captured radio chirp.
        if name in ('Launch','Track','Accel','Cabin'):
            m.layer(fade(self.gate[:round(.154*rate)],rate,.019,.083),p-.086,.014,pan)
        if name=='Track':
            m.layer(fade(self.key,rate,.022,.054),p+d-.033,.009,pan)
        return p+d

    def engines(self,m):
        rate=self.rate
        # The launch recording comes through the cabin hull. The high end
        # only opens briefly on the initial shock before low modes take over.
        launch=2.807/PLAY_RATE
        for name,dt,lo,hi,gain,rise,tail in (
                ('Fire',-.043,46,3230,.247,.061,.473),
                ('Plume',.016,51,1090,.213,.206,1.48),
                ('Wake',2.047,46,692,.147,.89,1.077)):
            raw=self.sources[name]
            bed=fade(normal(band(raw,rate,lo,hi)),rate,rise,tail)
            m.layer(bed,launch+dt,gain,pan=.021,far=.38)
            rim=fade(normal(band(raw,rate,240,hi)),rate,rise,tail)
            m.layer(rim,launch+dt+.016,gain*.24,pan=-.71)
            m.layer(rim,launch+dt+.023,gain*.22,pan=.81)

    def mix(self,m,start,calls,passes=()):
        # All markers come from the very same timebase as the three station passes.
        rng=np.random.default_rng(341+int(start))
        rate=self.rate
        def at(x):return (x-start)/PLAY_RATE
        def sound(d,lo,hi):
            v=sosfilt(butter(3,[lo,hi],fs=rate,btype='bandpass',output='sos'),rng.normal(size=round(rate*d)))
            return v/np.std(v)
        def pulse(at0,amp,f,decay):
            t=np.arange(int(rate*decay*6))/rate
            m.layer(np.sin(2*math.pi*f*t)*np.exp(-t/decay)*(1.-np.exp(-460*t)),at0,amp)
        for n in passes:
            p=at(STATIONS[n])
            # Three pairs of mechanical stops. The rotor crawls into phase,
            # locks hard and then overspeeds past the receiver.
            t=np.arange(int(3.*rate))/rate-1.17
            x=t/np.sqrt(.052+t*t)
            env=np.exp(-abs(t)*2.95)
            for d in (-1,1):
                whine=np.sin((2*math.pi/rate)*np.cumsum(289.-128.*x+5.*n+2*d))
                m.layer((.125*whine+.153*sound(3.,162,837))*env,p-1.17+.027*d,pan=.71*d,far=.28)
                for step in (-.15,-.075,.0,.081,.178):
                    u=np.arange(int(rate*.41))/rate
                    m.layer(sound(.41,89.,2130.)*np.exp(-u*34.)*.161,p+step+.008*d,pan=.64*d,far=.32)
            pulse(p,.76,44.2-1.63*n,.262)
            pulse(p+.052,.41,87.-n*3.01,.277)
            pulse(p+.183,.208,127.+n*6.2,.208)
            u=np.arange(int(rate*2.42))/rate
            m.layer(sound(2.42,33,167)*np.exp(-u*1.616)*.411,p+.002)
            m.layer(sound(2.42,223,1380)*np.exp(-u*2.01)*.19,p+.003)
        if 2 in passes:
            # Pre-charge the last race with the rumble from the same launch
            # as the count. Let the radio close into the ignition transient.
            when=at(STATIONS[2])
            rise=normal(band(self.sources['Plume'],rate,92,1520))
            m.layer(fade(rise,rate,1.37,1.07),when-4.061,.118,pan=.01,far=.47)
            plume=normal(band(self.sources['Wake'],rate,57,916))
            m.layer(fade(plume,rate,.932,1.56),when-.99,.116,pan=-.09,far=.33)
        previous=0.
        for name,mark in calls:
            p=at(mark)
            if p<previous+.07:raise ValueError(f'Overlapping radio before {name}')
            previous=self.speak(m,name,p)
            end=start+previous*PLAY_RATE
            limit={'Reply':2.32,'Track':STATIONS[0],'Accel':STATIONS[1],'Cabin':40.099}.get(name)
            if limit and end>=limit:raise ValueError((name,end,limit))
            if name=='Count' and not mark<STATIONS[2]<end:
                raise ValueError('Final boost outside the recorded count')
            print('TWE_RADIO',name,round(mark/PLAY_RATE,3),round(end/PLAY_RATE,3))
