"""Join the exact delivered SH07A runs to UE reference capture, image and sound audits.
Simulation channels are compared at every recorded tick, not only at screenshots.
"""
from run_lift import *
def compare(a,b):
    out={}
    before,after=[read(PROOF/(n+'.json'))for n in [a,b]]
    x,y=[read(PROOF/(n+'_frames.json'))for n in [a,b]]
    assert len(x)==len(y) and len(x)==after['frame']+1
    assert after['columns']==before['columns']
    assert all(after['assertions'].values()) and not after.get('failed')
    channels={key:sum(s[i]!=r[i]for s,r in zip(x,y))for i,key in enumerate(after['columns'])if key!='real'}
    ah,bh=[digest(Path(q['soundPath']))for q in [before,after]]
    # WindowPan originally used str(Guid) on this engine build (an object address).
    # Use the source movie's exported IDs together with its actual resolved object lists.
    initial=before['sequenceBindings']
    if a=='WindowPan':
        guids=read(PROOF/'SourceLens.json')['movie']['bindings']
        assert len(initial)==len(guids) and all(i[1]==q[1]for i,q in zip(initial,guids))
        initial=[[q[0],*i[1:]]for i,q in zip(initial,guids)]
    # Concurrent releases can be dispatched in any order within one tick.
    # Preserve each key's event order, value and exact frame.
    def keys(r):return sorted(r,key=lambda x:(x[0],x[1]))
    out.update(fromId=a,toId=b,sharedColumns=channels,count=len(x),inputsMatch=keys(before['inputs'])==keys(after['inputs']),
               perFrameOrderChanged=before['inputs']!=after['inputs'],
               SHA256=[ah,bh],audioMatch=ah==bh,gameClockRate=after['fps'],
               seq=after['sequenceBindings']==initial,duration=after['secondsRecorded'],
               fromInputs=len(before['inputs']),toInputs=len(after['inputs']),passed=sum(channels.values())==0 and ah==bh)
    print(a,b,len(x),'fields',len(channels),'differences',sum(channels.values()),ah==bh,out['seq'],out['inputsMatch'])
    return out
if __name__=='__main__':
    runs=[compare('WindowPan','FinalPan'),compare('MainSame','FinalPan'),compare('Main30','Final30')]
    source=B/'SoundLab/B4'
    r=read(source/'FinalComparison.json');q=read(source/'Cross/Results/S0753/Review.json')
    terms={};status={}
    for tag in ('Final30','Final60','FinalPan'):
        p=read(PROOF/(tag+'.json'));task=read(PROOF/(tag+'_process.json'))
        model=p['Rider']
        terms[tag]=dict(fps=p['fps'],frames=p['frame']+1,checks=len(p['assertions']),passed=all(p['assertions'].values()),
            errors=task['total'],exitCode=task['rc'],sequenceBindings=len(p['sequenceBindings']),
            handoff=p['phases'],stations=p['boost'],suit={k:v for k,v in model.items()if k not in ('samples','steps','renderers')},pauseWindows=len(p.get('stops',[])))
        status[tag]=p['status']=='ok' and task['total']==0 and task['rc']==0 and not p['failed']
    out={'pairs':runs,'actors':terms,'continuousSound':r['checks'],'audioCross':dict(checks=q['nchecks'],status=q['status'],issues=q['failed']),
        'verified':all(u['passed'] and u['seq']and u['inputsMatch'] for u in runs)and all(status.values())and not q['failed']and all(r['checks'].values())}
    write(PROOF/'Reprise.json',out)
    print(out['verified'])
    assert out['verified']

