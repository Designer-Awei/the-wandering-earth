from proof import *
def surface():
    a=Bus(14.68)
    for i,ground in enumerate(('','Snow','Deck')):
        base=i*3.44+.08
        for j,k in enumerate((1,3,5,2,4)):
            a.mix(pitch(sound(ground+'Tread'+str(k)),.984 if j%2 else 1.012),base+j*.392,db(.343))
            a.mix(pitch(sound(ground+'Surge'+str(k)),1.016 if j%2 else .967),base+1.93+j*.221,db(.506))
    a.mix(sound('JetBoost'),10.42,db(.41))
    a.mix(fade(sound('JetBed')[:N(1.3)],.186,.179),10.504,db(.247))
    a.mix(sound('JetBrake'),11.685,db(.454))
    a.mix(sound('FleetPass'),12.747,db(.275))
    print('LU',loudness(a.y),'TP',db(truepeak(a.y)))
    z=fade(a.y,.002,.169)*amp(min(-1.-db(truepeak(a.y)),-16.25-loudness(a.y)))
    safe_write(D/'Tests/Surfaces.wav',z)
if __name__=='__main__':surface()
