from proof import *
def cycle():
    m=Bus(10.8)
    def cue(k,t,gain,rate=1):
        m.mix(pitch(sound(k),rate),t,db(gain))
    for j in range(5):
        cue('Tread'+str([1,3,4,2,5][j]),.01+j*.382,.343,(.987,.972,1.,1.017,1.02)[j])
        cue('Surge'+str([1,3,4,2,5][j]),1.89+j*.216,.506,(1.,.972,1.012,1.017,.986)[j])
    cue('Lift',3.07,.49)
    cue('Land',3.714,.584)
    cue('SuitFold',4.074,.341)
    for j in range(2):
        t=4.365+j*2.13
        cue('Free',t+.158*1.70,.7)
        cue('Latch',t+(.536 if j else .481)*1.70,.49 if j else .39,1.22 if j else 1.11)
        cue('Seat',t+(.677 if j else .761)*1.70,.63 if j else .76,1.12 if j else 1.)
        if j==0:cue('Swap',t+1.74,.63)
    cue('JetOn',8.461,.311)
    cue('JetOff',9.147,.268)
    cue('JetBrake',9.696,.434)
    y=fade(m.y,.001,.16)
    print('LU',loudness(y),'tp',db(truepeak(y)))
    safe_write(D/'Tests/Field.wav',y*amp(min(-1.-db(truepeak(y)),-16.-loudness(y))))
if __name__=='__main__':cycle()
