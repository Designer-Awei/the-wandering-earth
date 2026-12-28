"""48 kHz production masters for the Apogee upgrade. No game-global gain changes."""
from pathlib import Path
import os,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'StationMix'))
from rail import *
import stems
source=DRY
STEMS=HERE/'Wav'; metadata=HERE/'Meta'
for p in (STEMS,metadata):p.mkdir(exist_ok=True)
def before(key):
    path=source/('S_OR_'+key+'.wav')
    v=load_json(META/(key+'.json'))
    assert hexsum(path)==v['sha256']
    for k,a in v['sources'].items():
        if k not in legal:raw(int(Path(k).stem),0,.075)
        used.setdefault(k,[]).extend(a['slices'])
    return sf.read(path)[0]
def write(key,place,x,lu,tp,amp0,kind='effects',loop=False,**extra):
    if not loop:x=fade(x,.00046,.014)
    z=clip(x,lu,tp,.81,loop);name='S_AP_'+key
    path=STEMS/(name+'.wav')
    sf.write(path,np.rint(32768*z).clip(-32768,32767).astype('int16'),SR,subtype='PCM_16')
    a,s=sf.read(path)
    assert s==48000 and truepeak(a)<.999 and np.isfinite(z).all()
    uses={k:{'author':legal[k][2],'license':legal[k][3],'source':legal[k][4],'sha256':legal[k][5],
        'slices':v} for k,v in sorted(used.items())}
    used.clear()
    info=dict(key=key,name=name,file=path.name,description=place,gain=amp0,loop=loop,bus=kind,
          channels=1 if a.ndim==1 else 2,frames=len(a),seconds=len(a)/SR,
          lufs=round(loudness(a),3),true_dbtp=round(float(db(truepeak(a))),3),
          rms_db=round(float(db(rms(a))),3),sha256=hexsum(path),sources=uses,**extra)
    dump(metadata/(key+'.json'),info)
    print(key,info['seconds'],'s',info['lufs'],'LUFS',info['true_dbtp'],'dBTP',flush=True)
def master():
    rows=[load_json(f) for f in sorted(metadata.glob('*.json'))]
    assert rows and all(hexsum(STEMS/r['file'])==r['sha256']for r in rows)
    dump(HERE/'Cues.json',[{k:v for k,v in r.items()if k!='sources'}for r in rows])
    print(len(rows),'cues ready',flush=True)
def charge():
    # Slow hydraulic preload, three contactors, counter-rotating magnetic whine, final null.
    b=Bus(1.65);d=1.548
    b.add(hit(1776,0,.428,.614,82,4610),0,-3.1)
    b.add(raw(1490,.023,1.084,.597,87,3750,.008,.37),.033,-8.1,-.31)
    b.add(tonefall(.64,'ram',50.,90.,.026,.211),.018,-3.64)
    b.add(mechswell(d,34.,57.9,'armature',partials=(1.,.67,.517,.237,.143),rough=.19,drift=.0063),0,-2.32,
          gainshape=[(0,-21),(.34,-7.),(1.41,.2),(1.53,-4.2)])
    for j,sg in enumerate((-1.,1.)):
        # Two phase-locked rotors at a minor second. Increasing harmonic density
        # and speed of interruption convey stored power without a glissando.
        p=T(d);u=p/d
        f=55.*(1.+sg*.027+.025*u+.002*np.sin(37.*p))
        w=2*np.pi*np.cumsum(f)/SR
        period=np.cumsum(2*np.pi*(2.08+22.73*u**3.)/SR)
        ripple=(.771+.229*np.sin(period+.14*sg))
        y=.57*np.sin(w)+.39*np.sin(w*2.007)+.23*np.sin(w*3.019)+.14*np.sin(w*4.91)
        y+=.114*np.sin(w*6.94)+.093*np.sin(w*9.33)
        y=np.tanh((1.57+1.93*u*u)*y*ripple)*ripple
        b.add(fade(y,.47,.047),0,-6.95,.71*sg,gainshape=[(0,-22.),(.58,-7.),(1.41,0.)])
        br=2*np.pi*np.cumsum((203.+8.7*sg+(53.-6.*sg)*u**1.22)*(1.+.003*np.sin(59.*p+sg)))/SR
        field=(.48*np.sin(br)+.37*np.sin(2.013*br)+.28*np.sin(3.023*br)+.09*np.sin(6.119*br))*ripple
        b.add(fade(field,.458,.026),0,-10.37,.76*sg,gainshape=[(0,-27.),(.75,-8.1),(1.367,0.)])
        b.add(env(noise(d,555+j,436,5161,2),u**2.4*ripple),0,-6.37,.87*sg)
        b.add(raw([3115,3181][j],1.17,d,.887,213,3611,.36,.16,flip=True),0,-6.4,.667*sg,
              gainshape=[(0,-23.),(.77,-8.3),(1.403,.18)])
        b.add(raw([3006,3008][j],1.83,1.28,.81,399,9567,.104,.351,flip=True),.25,-10.1,.94*sg)
    for i,t in enumerate([.022,.535,1.055]):
        p=[-.55,.03,.55][i]
        b.add(hit([3063,3061,3062][i],0,.179,.686+.049*i,232,8491),t,-5.2+i,p)
        b.add(hit(2206,i,.213,.68+.1*i,437,5650),t+.027,-8.+i,p)
        b.add(pulse(.339,62+i*8.,142,.016,.107,.003,harm=.43),t+.011,-2.8+i*.27)
        b.add(modes(.339,[94.+i*14.,183.+i*13.,372.+i*54.,603.+i*119.],.107,i+7543),t+.014,-8.11,p)
        b.add(hit(1776,0,.242,.473+.071*i,126,3280),t+.046,-6.617+i,p)
    for j,end in enumerate([.39,.66,.86,1.014,1.142,1.251,1.343,1.423,1.483]):
        b.add(torn(.083,'rel'+str(j),562,7231,.009,.018),end,-14.1+j*.55,(-1)**j*.5)
        b.add(hit(2206,j%3,.073,.79+.008*j,250,4251),end,-14.3+j*.612,(-1)**j*.55)
    b.add(raw(1023,0,.81,.93,32,423,.012,.092,flip=True),.727,-2.24)
    b.add(hit(1092,2,.094,.841,328,7283),1.449,-1.87,.21)
    b.add(fade(modes(.413,[239.,417.,645.,937.,1282.],.174,'gap',.22)[::-1],.12,.013),1.11,-6.16,.1)
    y=ramp(b.shape(.001,.044,30,10660),[(0,-.5),(.73,-.41),(1.25,1.),(1.493,2.),(1.515,-.77),(1.566,-56.),(1.643,-80.)])
    y=center_low(compress(y,-13.9,1.74,.011,.121),140.)
    write('Charge','三组电容 · 锁闭、同步、吸气与静默',y,-13.7,-3.1,.695)
def exit_wave(i):
    # Cabinet concussion is followed by the long ringing recoil frame. The energy tail
    # lives on the barrel, while terminal detonation has its own emitter and clock.
    k='Fire'+str(i+1);b=Bus(3.26)
    a=1.+[.0,-.039,.058,-.071,.025][i]
    base=before('Fire'+str(i%3+1))
    b.add(base,0,-1.9,gainshape=[(0,0.),(.054,.0),(.174,-1.7),(.269,-4.4),(.553,-2.2)])
    b.add(tonefall(1.034,k+'front',41.2*a,122.,.054,.294),.006,-2.45)
    b.add(torn(.747,k+'shockrear',72,447,.019,.157),.043,-3.1)
    b.add(torn(.967,k+'upper',377,3164,.028,.143,2),.001,-3.58)
    b.add(mechswell(.348,347*a,66.1,k+'rail',partials=(1.,.46,.48,.19,.12),rough=.24),.001,-5.17,
          gainshape=[(0,-8),(.043,0),(.19,-6),(.34,-27)])
    for j,sg in enumerate([-1.,1.]):
        b.add(hit(1776,j,.47,.467+.075*j,189,5648),.089+.021*j,-4.83,.66*sg)
        b.add(hit(387,j,.661,.54+.07*j,1384,8331),.154+.044*j,-12.97,.78*sg)
        b.add(raw([3115,3181][j],1.01+.433*i,2.66,.791*a,74,2960,.06,.695),.045,-5.84,.69*sg,
             gainshape=[(0,-7.),(.139,-.4),(.334,-2.2),(.871,-8.),(1.887,-16.)])
    b.add(radiation(b.y[:N(.336)],k+'pylon',3.1,.93),.016,-7.1)
    b.add(modes(1.62,[61.28,95.23,133.7,179,223.,387.],.227,k+'stub'),.143,-6.24)
    x=eq(b.shape(.00014,.598,31,13496),(89,1.6),(266,-1.49),(759,1.016),(1551,.85),(3845,-1.55))
    x=center_low(compress(x,-13.,2.1,.005,.119),141.)
    write(k,'质量加速炮 · 第 %d 发出膛及炮架回震'%(i+1),x,-11.86,-1.99,.986)
def heavy():
    # Separate puncture, delayed airframe breach and resonance of the station truss.
    b=Bus(1.573)
    b.add(before('Impact1'),0,-2.22)
    b.add(hit(1776,1,.445,.398,83,7318),.008,-2.31,-.29)
    b.add(tonefall(.911,'double',51,168,.026,.165),.038,-2.99)
    b.add(hit(2206,2,.376,.414,703,7149),.077,-5.9,.71)
    b.add(torn(.792,'vents',328,5107,.023,.114,2),.045,-3.9)
    b.add(raw(1023,0,1.28,.736,71,2217),.034,-4.68)
    write('Impact1','破甲 · 刺入与撕裂',center_low(b.shape(.00036,.32,34,9110),121.),-13.0,-2.48,.897)
    b=Bus(5.13)
    b.add(before('Heavy'),0,-1.96)
    b.add(tonefall(1.67,'bulk',39,106,.061,.364),.327,-2.74)
    b.add(torn(1.851,'slab',93,2230,.027,.323,2),.319,-3.9)
    b.add(raw(3181,2.52,3.39,.641,41,1897,.006,.772),.382,-6.21,.19)
    for j,m0 in enumerate([.724,1.136,1.55,2.417]):
        b.add(hit([1776,1808,1807,2206][j],0,.831,.509+.041*j,136,4481),m0,-5.2-j*1.968,.45*(-1)**j)
        b.add(raw(1023,.013,1.45,.938-.059*j,38,634),m0+.031,-5.94-j*1.81)
    y=center_low(compress(b.shape(.0001,.6,30,8770),-14.,1.9,.012,.157),129.)
    write('Heavy','分段殉爆 · 龙骨断裂与舱室泄压',y,-13.7,-2.42,.868)
def station():
    import receiver
    key='FiveB'
    receiver.RAW=HERE/'Takes'
    x=receiver.load_take('RadioReady',key,0.,1.52,.004,1.)
    y=receiver.mic(x,'RadioReady')
    write('RadioReady','调度 · 五发装填完毕！',y,-14.1,-3.3,.48,'radio',take=load_json(HERE/('Takes/'+key+'.json')))
if __name__=='__main__':
    charge()
    for i in range(5):exit_wave(i)
    heavy()
    station()
    master()
