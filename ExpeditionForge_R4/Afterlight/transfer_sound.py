"""A 7.8 second transit cue on the real map plus a soft short suit impact in both environments."""
from resonance import *
from cabin import QB,B,copy
FOLDER=QB/'SoundLab'/'Cockpit'
def printmix(name,data,dbtarget,peak=-2.9,mono=False):
    path=FOLDER/('S_PS_'+name+'.wav')
    x=lp(data,16880.,33.)
    y,g=peakguard(x*db(dbtarget-rmsd(x)),peak)
    sf.write(path,y.mean(axis=1)if mono else y,S,subtype='PCM_16')
    report={'name':name,'duration':len(y)/S,'stats':metrics(path),'db':rmsd(y),'maxReduction':float(-20*np.log10(g.min())),'hash':sha(path)}
    print(name,report['stats'],report['duration'])
    return report
def cue():
    d=7.8
    b=Pit('Threshold')
    for t0,ch,d0,loud in [(0.,(31,38,50,57,62),2.72,-4.41),(1.86,(34,41,53,57,65),3.82,1.47),(4.91,(38,45,53,57,64),3.77,.06)]:
        for j,(nm,vol)in enumerate([('cb',3.26),('vc',1.61),('horn',1.14),('vla',-1.67),('vn',-2.64)]):
            b.note(t0+j*.017,nm,ch[j],d0,-24.9+loud+vol,att=.348,rel=.77,expr=(.713,.851,1.,.88,.736))
        b.pad(t0,ch[0]-12 if ch[0]>33 else ch[0],d0,-22.3+loud,att=.48,rel=1.24)
    for a,n,lg in [(2.18,57,-23.41),(3.03,60,-26.17),(3.667,65,-23.6),(4.716,64,-24.7),(5.432,62,-23.647)]:
        b.note(a,'pno',n,2.894,lg,pan=-.092)
        b.note(a+.025,'horn',n,1.31 if a<5. else 2.18,lg+.52,pan=.161)
    b.vowel(1.755,57,4.61,-27.81,-.211)
    z=Scene('Clamps')
    z.sound(3225,.0,47.11,7.871,.481,-25.123,44.,1145.,.084,1.36,pan=(.28,-.37,.216))
    z.sound(2118,.062,.053,6.28,.641,-29.92,188.,4678.,.261,.539,pan=(-.19,.514,-.722,.0))
    z.sound(1773,.076,.0,1.089,.571,-18.23,76.,4346.,.006,.31,pan=.362)
    z.bell(.154,587.33,-26.273,1.436,-.354)
    z.bell(.279,880.,-34.875,1.121,-.329)
    z.stretch(2.137,1.587,-18.4,-.577,.74)
    z.pulse(2.138,39.,-11.723,2.72)
    z.sound(146,1.221,38.261,5.143,.401,-19.856,39.,1391.,1.394,1.035,pan=(-.14,.289,.004))
    z.wash(1.76,4.571,163.,2131.,-24.018,atk=1.286,rel=1.18,sway=.52,speed=.24)
    z.stretch(5.19,1.17,-17.829,.635,.58)
    z.pulse(5.263,48.,-15.514,1.914)
    z.sound(2205,4.793,.062,2.824,.474,-20.51,139.,3388.,.126,.884,pan=(.524,-.47))
    for t,k,level,pan in [(5.34,1771,-25.774,-.251),(5.528,3061,-23.51,.244),(6.239,3062,-23.9,-.201),(6.4,1773,-26.6,.117)]:
        z.sound(k,t,.0,.941,.56,level,91.,3962.,.012,.32,pan=pan)
    z.bell(6.342,440.,-25.4,1.867,-.15);z.bell(6.539,659.25,-28.39,1.98,.326)
    fx=z.mix(.226,12780.,2.81,33.)[:sec(d)]
    bed=b.mix(.288,14325.,3.96,26.)[:sec(d)]
    t=clock(d)
    air=readpart('../../Art/Sound/S_PS_VoiceLift')
    v=np.zeros_like(fx);p=sec(.369);v[p:p+len(air)]=air
    return printmix('Reel22',fade(((fx*db(-2.723)+bed*db(-2.455))*ride([(0.,.834),(.24,.418),(1.47,.412),(2.23,1.),(5.1,.908),(7.5,.873)],t))+1.163*v,.041,.483),-16.731)
def hit(space):
    x=Scene('Shoulder')
    x.sound(1836,.0,.396,.45,.832 if space else 1.017,-10.92,38.,1168. if space else 3178.,.002,.218)
    x.sound(1108,.002,.199,.414,.643 if space else .823,-18.17,132.,2713.,.004,.297,pan=.131)
    x.sound(1104,.021,.341,.341,.764,-22.3,159.,3173.,.026,.207,pan=-.228)
    x.sound(1103,.052,.032,.553,.932 if space else 1.078,-20.15 if space else -22.75,78.,3992.,.035,.147)
    x.beat(.0,.329,246.,57.1,-10.27,k=.028,atk=.003,dec=.094,harm=.51)
    x.beat(.032,.237,148.9,67.,-16.2,k=.048,atk=.01,dec=.087,harm=.33,pan=.131)
    x.wash(.02,.314,292.,1521.,-21.8,atk=.033,rel=.237,pan=.171)
    if space:x.bell(.029,784.,-40.24,.392,.111)
    name='V'if space else'D'
    length=.674
    added=x.mix(.142 if space else .22,4361. if space else 8498.,1.18,26.)[:sec(length)]
    return printmix('Dent'+name,fade(added,.002,.111),-21.32,-3.3,True)
if __name__=='__main__':
    report={'reel':cue(),'ground':hit(False),'space':hit(True),'records':usage}
    (FOLDER/'Transit.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
