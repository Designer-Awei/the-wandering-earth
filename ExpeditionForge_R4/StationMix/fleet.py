"""Mono signals for tracked emitter motion. Panning and Doppler live in the game."""
from rail import *
def drive(i):
    k='Drive'+str(i+1);d=[3.52,4.16][i];l=d+1.12
    b=Bus(l,1)
    b.add(raw([3006,3008][i],1.483,l,[1.39,1.28][i],61,4320,.0,.0),0,-3.2)
    b.add(raw([3008,3006][i],1.263,l,[.657,.59][i],43,2278,.0,.0),0,-4.1)
    b.add(raw(3225,25.+3*i,l,.893+i*.21,51,581,.0,.0),0,-9.4)
    b.add(raw(1486,.72,l,1.13,879,7900,.0,.0),0,-10.2)
    t=T(l);v=1 if not i else 1.239
    f=94*v*(1.+.024*np.sin(2*np.pi*.811*t)+.027*np.sin(2*np.pi*1.19*t))
    ph=2*np.pi*np.cumsum(f)/SR
    y=np.sin(ph*.5)+.34*np.sin(ph)+.32*np.sin(ph*2.002)+.15*np.sin(ph*3.02)
    b.add(y,0,-9.6,kind='short')
    shear=(np.sin(ph*3.75+.513*np.sin(ph*.191))+.46*np.sin(ph*6.516))*np.sin(ph*.036)
    b.add(shear,0,-13.2,kind='short')
    b.add(noise(l,k+'plasma',457,4711)*(.91+.18*np.sin(ph*.074)),0,-6.53)
    b.add(noise(l,k+'engine',98,736),0,-4.63)
    z=loopfold(b.y,N(d))
    y=cycleproc(z,lambda x:compress(eq(band(x,38,8756),(88,.63),(228,-1.3),(511,2.),(2167,1.33)),-21,2.3),.48)
    emit(k,y,'编队发动机 · '+('长翼' if not i else '双发'),-15.6,-3.4,.526,True,'pass')
def gun(i):
    k='Volley'+str(i+1);v=1. if i==0 else .82
    b=Bus(2.76,1)
    for j,t in enumerate(([.0001,.221,.572] if not i else [.0001,.097,.448])):
        b.add(raw([1808,1807,1806][(i+j)%3],0,.52,.71*v+j*.074,123,6109),t,-2.7-j*1.64)
        b.add(tonefall(.414,k+str(j),72*v,146,.018,.106),t+.005,-2.26-j*1.64)
        b.add(hit([2206,952,1776][j],0,.377,.638*v,207,6141),t+.016,-6.73-j*1.59)
        b.add(torn(.541,'strip'+k+str(j),308,1437,.014,.119),t+.007,-7.04-j*.84)
    b.add(raw(1023,0,2.28,.847,62,1867),.031,-6.1)
    b.add(raw([3181,3115][i],2.449+i*.617,2.44,.912,91,1901,.028,.646),.089,-7.02,gainshape=[(0,-1.),(.36,1.3),(.768,-3.31),(1.88,-12.4)])
    y=eq(b.shape(.0005,.23,51,3389),(195,-1.),(781,2.5),(1992,-2))
    emit(k,y,'远处舰炮齐射 · '+('友军' if not i else '敌军'),-15.6,-3.8,.336,False,'distant')
def rip(i):
    k='Burst'+str(i+1);v=[1.17,.857][i];b=Bus(.911,1)
    for j,t in enumerate([0,.078,.157,.334]if i else [0,.151,.244]):
        b.add(hit(2949,0,.117,.774*v,347,8039),t,-4.78-j*.93)
        b.add(hit(1808,0,.214,.842*v,216,3268),t,-3.1-j*1.24)
        b.add(tonefall(.234,k+str(j),128*v,312,.021,.063),t+.004,-3.9-j*.91)
        b.add(torn(.235,k+str(j),408,4190,.003,.046),t+.002,-5.5-j*1.15)
    b.add(raw(1806,0,.705,.74,146,2047),.037,-6.97)
    emit(k,b.shape(.00034,.146,141,5150),'航炮点射 · '+('蓝队'if not i else '红队'),-15.7,-3.5,.303,False,'distant')
def near():
    b=Bus(1.96,1)
    b.add(raw(1807,0,.326,.717,98,6453),0,-2.3)
    b.add(tonefall(.715,'near',62.,96.,.061,.207),.008,-1.8)
    b.add(raw(1023,.002,1.643,.982,60,2938),.003,-2.1)
    b.add(hit(1776,0,.991,.483,348,3962),.036,-7.85)
    b.add(raw(3115,1.416,1.614,.71,131,3089,.016,.761),.121,-5.81,gainshape=[(0,.1),(.37,-1),(.71,-11.)])
    b.add(hit(387,0,.662,.618,523,6927),.083,-10.11)
    emit('Spall',b.shape(.00031,.226,48,5969),'掩体中弹与剥落',-15.2,-3.59,.399,False,'distant')
    b=Bus(.471,1);t=T(.471)
    f=np.interp(t,[0,.069,.112,.193,.471],[2873,1780,933,562,391])
    ph=2*np.pi*np.cumsum(f)/SR
    z=(np.sin(ph)+.44*np.sin(ph*1.471)+.236*np.sin(ph*2.027))*(.25+np.exp(-np.abs(t-.088)*17.))
    b.add(fade(z,.086,.308),0,-9.1)
    b.add(torn(.44,'pass',821,11324,.063,.092),0,-2.91)
    b.add(hit(2949,0,.262,.866,463,9660),.069,-2.03)
    b.add(hit(2206,0,.226,1.211,521,9283),.088,-5.7)
    emit('Shear',b.shape(.016,.126,380,12383),'近失弹掠过头盔',-15.2,-3.2,.375,False,'distant')
def warn():
    b=Bus(1.57,1)
    b.add(raw(1808,0,.488,.558,135,8193),.0002,-1.52)
    b.add(raw(1023,0,1.391,.859,63,2598),.023,-4.7)
    b.add(tonefall(.854,'counter',84.,341.,.067,.169),.004,-2.42)
    b.add(torn(.78,'swoop',431,2928,.004,.151),.016,-4.33)
    b.add(hit(1776,0,.685,.784,240,4170),.093,-6.27)
    b.add(mechswell(.532,572,179,'pulse'),.01,-13.7)
    emit('Broadside',b.shape(.00016,.287,66,6508),'突击舰双炮开火',-13.86,-3.7,.535,False,'distant')
if __name__=='__main__':
    for i in [0,1]:drive(i);gun(i);rip(i)
    near();warn();summary()
