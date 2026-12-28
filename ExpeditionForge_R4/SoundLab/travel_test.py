from proof import *
def glide(x,curve):
    phase=np.cumsum(curve)-curve[0]
    z=np.arange(len(x))
    return np.stack([np.interp(phase,z,x[:,c],period=len(x))for c in range(2)],axis=1)
def road(d=8.4):
    t=T(d);v=np.interp(t,[0,.967,3.45,3.74,6.98,d],[0,.12,.815,.596,.958,.23])
    load=np.interp(t,[0,.847,3.49,3.578,4.34,6.71,7.018,d],[0,.33,.842,.147,.87,.987,.1,.03])
    m=Bus(d)
    a=glide(sound('HaulerBed'),.78+.652*v+.195*load)
    b=glide(sound('RumbleBed'),.71+.58*v)
    c=glide(sound('WhiteoutBed'),.856+.19*v)
    m.mix(env(a,.121+.081*v+.064*load));m.mix(env(b,v*.129));m.mix(env(c,.267*(.673+.354*v)))
    return fade(m.y,.039,.23)
def assembly():
    seq=[]
    for k in ['Hangar','Pressure','AscentBed','JetBed','ReactorBed']:
        y=sound(k)[N(.35):N(3.08)]
        seq.append(fade(level(y,-18,'rms'),.013,.121))
    x=np.concatenate(seq)
    safe_write(D/'Tests/Beds.wav',x)
    a=road()
    print('Road',loudness(a),db(truepeak(a)))
    safe_write(D/'Tests/Road.wav',a*amp(min(-1.-db(truepeak(a)),-16-loudness(a))))
if __name__=='__main__':assembly()
