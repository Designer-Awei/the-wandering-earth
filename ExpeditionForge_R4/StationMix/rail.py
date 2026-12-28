"""Very close structural transmission on a crewed orbital mass driver.
No impact is baked into the shot. Leave a valley for the actual time-of-flight.
"""
from stems import *
def torn(d,seed,lo,hi,delay,decay,n=1):
    t=T(d);z=noise(d,seed,lo,hi,n)
    return env(z,-np.expm1(-t/delay)*np.exp(-t/decay))
def tonefall(d,seed,root,attack,sweep,decay):
    t=T(d);w=2*np.pi;g=rng(seed)
    # Three large structures flex with slightly different release times.
    f=(root+attack*np.exp(-t/sweep)+14*np.exp(-t/.124))
    p=w/SR*np.cumsum(f*(1.+.007*noise(d,seed,1.,24.)))
    q=np.sin(p)+.37*np.sin(2.01*p-.73)+.23*np.sin(3.04*p+.21)+.121*np.sin(4.11*p)
    return fade(np.tanh(q*1.44)*np.exp(-t/decay),.002,.077)
def chamber(i):
    k='Fire'+str(i+1);v=[1.,.938,1.061][i];d=[2.435,2.51,2.63][i]
    # Primer, rails throwing open and the first front of the shock.
    b=Bus(d)
    b.add(hit([3063,3062,3061][i],0,.051,.73*v,670,9860),.0002,-5.6)
    b.add(hit(2949,0,.068,.64*v,1600,11840),.0006,-4.3,.068)
    b.add(torn(.205,k+'arc',652,12975,.00044,.038),.001,-3.3)
    b.add(raw([1807,1808,1807][i],0,.32,.94*v,153,8500),.002,-1.4)
    b.add(torn(.227,k+'p',243,2393,.0011,.072),.005,-1.96)
    # Wide expanding blast front, different arrival on the operator's shoulders.
    for s in [-1,1]:
        pos=.018+s*.0079
        b.add(raw([1808,1807][s>0],0,.507,(.79+.214*s)*v,206,6151),pos,-4.3,s*.734)
        b.add(torn(.67,k+'c'+str(s),270,3362,.023,.112),pos+.004,-6.1,s*.896)
        b.add(raw([3115,3181][s>0],[1.277,2.34][s>0]+i*.097,1.28,.937*v,184,2617,.005,.53),
              pos+.036,-6.93,s*.653,gainshape=[(0,-3),(.069,1.),(.23,-4),(.45,-14),(.89,-17)])
    # The falling pressure lasts longer than a rifle burst. Keep its bottom centered.
    belly=Bus(.912,1)
    belly.add(tonefall(.85,k,46.*v,182.,.026,.233),.0031,-1.7)
    belly.add(raw(1023,0,.94,.838*v,43,316),.006,-2.89)
    belly.add(torn(.774,k+'shock',48,249,.018,.19),.011,-4.4)
    body=sat(level(belly.y,-.58),2.66)
    b.add(body,0,.43,gainshape=[(0,-1.),(.045,.4),(.135,0.),(.269,-4.7),(.41,-11.)])
    # A 112 cm slide reaches its stop just after frame three at 60 Hz.
    b.add(hit(1776,0,.535,.451*v,129,3890),.063,-3.1,-.23)
    b.add(pulse(.491,69*v,88,.024,.095,.002,harm=.4),.069,-1.49)
    b.add(hit(1092,2,.208,.59*v,349,6688),.084,-8.9,.36)
    b.add(modes(.754,[108*v,147*v,188,306,419,851],.149,k+'steel'),.068,-8.1,-.067)
    # Expanding pressure ring dies away; the far side of the seat rebounds.
    b.add(raw(1490,.033,.743,.483*v,328,4481,.058,.324),.144,-10.8,-.281)
    b.add(hit(1771,0,.43,.68,272,4579),.191,-11.41,.35)
    b.add(raw(3115,3.378+i*.34,1.767,.803*v,64,1948,.056,.491),.19,-13.7,.23,
          gainshape=[(0,0),(.332,-4.),(1.6,-12.)])
    b.add(radiation(b.y[:N(.278)],k+'truss',2.84,.908),.024,-6.75)
    for j,dd in enumerate((.381,.691,.837,1.233)):
        b.add(hit([2206,1773,1824,378][j],0,.418,.559+j*.08,268,5721),dd,-14.8-j*.5,.51*(-1)**j)
    y=eq(b.shape(.00019,.19,28,13280),(62,.87),(164,-.84),(419,-1.18),(1550,1.22),(3740,-1.7))
    y=center_low(y,141.)
    # Deliberately not peak-normalised to the same action strength as hand weapons.
    y=compress(y,-12.,2.4,.006,.139,6.,.008)
    y=ramp(y,[(0,.48),(.022,.18),(.165,.3),(.24,-.6),(.367,-3.9),(.69,-3.),(1.68,-5.)])
    emit(k,y,'重炮出膛与后坐止挡 '+str(i+1),-10.55,-1.78,.989)
def induction():
    # Curved rise, lock clack and hard suction before release. Abort uses its own cue.
    d=.7;b=Bus(d)
    b.add(received('Charge'),0,-5.7)
    for i,j in enumerate((-1,1)):
        b.add(mechswell(.619,69+6*i,302+34*i,'bank'+str(i),(1.,.49,.41,.21,.073),.112,drift=.011),
              .008,-4.3,j*.443,gainshape=[(0,-19),(.235,-8.),(.48,-1),(.574,.2),(.619,-20)])
        b.add(raw(1486,2.48+i*.16,.566,1.1,736,6130,.231,.061,flip=True),.052,-8.2,.61*j)
    b.add(raw(1023,0,.574,.79,48,716,.041,.094,flip=True),.016,-3.4)
    b.add(modes(.207,[115,201,342,733,1024],.071,'bar'),.026,-3.7)
    b.add(hit(1776,0,.157,.591,179,5577),.493,-4.5)
    b.add(hit(1092,1,.087,.873,476,5210),.521,-2.1)
    y=ramp(b.shape(.001,.037,42,9100),[(0,-1),(.26,1),(.521,1.1),(.558,0.),(.603,-13),(.632,-39),(.664,-62),(.699,-80)])
    emit('Charge',center_low(y,137.),'重炮锁闭与蓄能',-14.8,-3.83,.682)
def contact():
    for i in (1,2):
        t='Impact'+str(i);b=Bus(1.31 if i==1 else 1.07)
        v=1. if i==1 else 1.274
        b.add(raw(1807,0,.324,.611*v,187,5262),0,-1.24)
        b.add(hit(2206,2,.326,.586*v,353,7413),.003,-3.22,.057)
        b.add(tonefall(.54,t,55.*v,195,.017,.127),.0043,-.86)
        b.add(torn(.415,t,165,1170,.009,.161),.007,-3.61)
        for l,r in enumerate((-.63,.577)):
            b.add(hit(1776,l,.74,(.37+.133*l)*v,159,5220),.031+l*.027,-7.,r)
            b.add(hit(387,0,.407,(.54+.27*l)*v,477,10347),.049+l*.021,-9.95,r)
        b.add(radiation(b.y[:N(.311)],t,2.1,.88),.019,-5.33)
        y=ramp(b.shape(.00035,.21,32,9570),[(0,.55),(.093,0.),(.306,-5.4),(.53,-6.6)])
        emit(t,center_low(y,135.),'弹着 · '+('重型舰体贯穿'if i==1 else '小型目标爆裂'),-12.74,-2.32,.864 if i==1 else .798)
if __name__=='__main__':
    induction()
    for i in range(3):chamber(i)
    contact()
