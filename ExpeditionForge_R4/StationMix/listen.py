"""Review copies. The level comparison stays sample-for-sample with the UE masters."""
from master import *
OUT=D/'Preview'
OUT.mkdir(exist_ok=True)
REF='bastion-BroadsideRefMix'
A='soundcheck-BroadsideMix3'
BETA='soundcheck-CoreMix3'
def checked(tag):
    r,f,x=loadrec(tag);report=load_json(D/'Analysis'/(tag+'.json'))
    assert all(r['assertions'].values()) and report['hash']==hexsum(f)
    assert report['mix']['full_scale_count']==0 and report['mix']['dBTP']<0
    return report,r,x
def edge(x,fadein=.027,fadeout=.105):
    x=x.copy()
    for n,z in ((N(fadein),x),(N(fadeout),x[::-1])):
        z[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
    return x
def writewav(key,x):
    assert np.max(np.abs(x))<1
    f=OUT/(key+'.wav')
    sf.write(f,x,SR,subtype='PCM_24')
    y,s=sf.read(f)
    assert s==SR and y.shape==x.shape and np.max(np.abs(x-y))<1.3e-7
    print(key,len(y)/SR,'s',meter(y)['peak'],'dBTP')
    return dict(file=f.name,sha256=hexsum(f),seconds=len(y)/SR)
def comparison():
    clips=[];sources=[]
    for tag in (REF,A):
        m,r,x=checked(tag)
        shot=m['shots'][1]
        row=r['activations'][1]
        assert row['type']==1 and row['fired']==1059 and row['arrived']==1071
        t=shot['fire']['seconds']
        n=N(t)-N(2.32)
        y=edge(x[n:n+N(7.)])
        assert np.array_equal(y[N(.1):N(6.8)],x[n+N(.1):n+N(6.8)])
        clips.append(y)
        sources.append(dict(tag=tag,source=m['hash'],start=n,shot=t,metrics=shot['energy']['fire']))
    assert sources[0]['start']==sources[1]['start']
    ab=writewav('Broadside_AB',np.concatenate([clips[0],np.zeros((N(.75),2)),clips[1]]))
    ab.update(sources=sources,b_start=7.75,fire=[2.32,10.07],gain_db=[0,0])
    m,r,x=checked(BETA)
    anchor=N(m['shots'][2]['fire']['seconds'])
    final=writewav('Reactor',edge(x[anchor-N(3.65):anchor+N(9.35)]))
    final.update(tag=BETA,source=m['hash'],fire=3.65,gain_db=0.)
    dump(D/'Analysis/Listen.json',dict(AB=ab,Core=final))
def music():
    # A standalone arrangement of the game's four score tracks, outside the gameplay takes.
    n=N(51.2);t=np.arange(n)/SR
    smooth=lambda a,b:.5-.5*np.cos(np.pi*np.clip((t-a)/(b-a),0.,1.))
    def stereo_gain(z):return np.broadcast_to(z,(n,))[:,None]
    pulse,march,crest,release=[signal(k) for k in ('Pulse','March','Crest','ClearSky')]
    assert pulse.shape==march.shape==crest.shape==(n,2)
    x= pulse*stereo_gain(.66-.104*smooth(26.,35.))
    x+=march*stereo_gain(.035+.497*smooth(5.3,15.3))
    x+=crest*stereo_gain(.133*smooth(10.4,16.)+.397*smooth(21.6,25.6))
    end=N(51.2);start=end-N(.604)
    y=np.zeros((start+len(release),2))
    y[:end]=x*stereo_gain(smooth(0.,.22)*(1.-smooth(50.27,51.2)))
    y[start:]+=release*.676
    y*=min(10**((-17.4-loudness(y))/20.),.78/truepeak(y))
    dump(D/'Analysis/ScoreCut.json',writewav('Perigee_Score',y))
if __name__=='__main__':
    comparison()
    music()
