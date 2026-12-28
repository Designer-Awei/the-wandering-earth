"""Read isolated input telemetry. Test both sides of the two-person seal.
Build a second, geometric verification path for the actual saved Orbit collision scene.
"""
from cabin import *
import math, gzip, sys
from collections import Counter
def inspect(rev,tag,save=False):
    path=B/'Ground/B4/Records'/rev/tag
    trace=path/'trace.jsonl.gz'
    with gzip.open(trace,'rt',encoding='utf8')as h:
        a=[json.loads(x) for x in h]
    def level(n):return [r for r in a if r['level']==n]
    def unique(it):return [v for i,v in enumerate(it)if i==0 or v!=it[i-1]]
    road,bay,space=map(level,(1,2,4))
    escort=[r for r in space if 'escort'in r]
    assert escort
    rolling=[r for r in escort if 7<=r['obs']['Checkpoint']<=11]
    metrics=[r['escort']for r in rolling]
    def ids(r):return r['chapter_frame']
    def subject(r):return r['escort']['pos']
    direct=[subject(r) for r in rolling]
    walk=[r['xyz']for r in rolling]
    dist=[math.dist(p,q) for p,q in zip(direct,direct[1:])]
    seals=[r for r in rolling if r['obs']['Checkpoint']==9]
    first=seals[0]
    returning=next(r for r in rolling if r['obs']['Reentered'])
    p=first['xyz'];q=subject(first)
    def effect(w):
        z=[r['obs']for r in w]
        ads=[u for u in z if u['HoldAim']]
        held=[u for u in z if u['SightCoupled']]
        assert all(u['HoldAim']and not u['InCut'] and not u.get('OnBastion')and u['SightForce']>0 for u in held)
        return dict(aim=len(ads),pulled=len(held),onswitch=sorted(set(u['SightLast']for u in held)),
            maxWeight=round(max(u['SightForce']for u in z),4),maxYaw=round(max(abs(u['SightDX'])for u in z),4),
            maxPitch=round(max(abs(u['SightDY'])for u in z),4),dings=max(u['Dings']for u in z),
            minLife=round(min(u['Life']for u in z),2),positioned=sum(u['ImpactLocated']and u['WoundAge']<.74 for u in z))
    ground=effect(bay); orbit=effect(space)
    assert ground['pulled']>0 and ground['dings']>0
    assert all(0<i<=7 for i in ground['onswitch'])
    at=next(r for r in rolling if r['obs']['Checkpoint']==8)
    active=[x for x in rolling if x['obs']['Checkpoint']==8]
    assert all(r['obs']['CaptureAge']==0 for r in active if r['xyz'][0]>0)
    assert -682.1<p[0]<-301.9 and math.hypot(p[1],p[2]-177)<127.1, p
    assert -712.1<q[0]<-111.9 and abs(q[1])<84.1 and abs(q[2]-177.)<72.1,q
    assert returning['xyz'][0]<-1037. and subject(returning)[0]<-945.
    out=dict(source=rev+'/'+tag,hash=digest(trace),native=read(path/'meta.json')['complete'],
        ground=ground,space=orbit,voice=unique([r['obs']['VoiceCode'] for r in road]),
        escort=dict(samples=len(rolling),moveFrames=sum(d>.02 for d in dist),
            maxTranslation=round(max(dist),3),largestStepAt=ids(rolling[dist.index(max(dist))]),
            maxSpeed=round(max(x['TowSpeed'] for x in metrics),2),maxSeparation=round(max(x['FollowSpan']for x in metrics),3),
            detours=max(x['Detours']for x in metrics),contacts=max(x['ContactCount']for x in metrics),resets=max(x['Recoveries']for x in metrics),
            maxTrailDepth=max(x['TrailDepth']for x in metrics),outsideWait=sum(r['xyz'][0]>0 for r in active),
            request=ids(at),sealed=ids(first),pilot=p,suit=q,reentered=ids(returning),
            reentryPos=[returning['xyz'],subject(returning)]))
    print(json.dumps(out,ensure_ascii=False,indent=1),flush=True)
    assert out['escort']['resets']==0 and out['escort']['maxTranslation']<67.
    assert out['native']
    if save:
        (QB/'Checks/escorted.json').write_text(json.dumps(dict(source=out['source'],pilot=walk,follow=direct)),encoding='utf8')
    (path/'pilot_escort.json').write_text(json.dumps(out,indent=1),encoding='utf8')
if __name__=='__main__':inspect(sys.argv[1],sys.argv[2],'--clearance'in sys.argv)
