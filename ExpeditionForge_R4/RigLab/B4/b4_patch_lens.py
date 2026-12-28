"""Offline revision of the first-person right upper-arm fabric. No movement or camera editing."""
from b4_sleeve import *
DST=Q/'Corrections/Sleeve'
def prepare():
    DST.mkdir(exist_ok=True,parents=True)
    neutral=SRC/'Apron.npz';orig=np.load(neutral)
    a=Aperture('Team_Main60')
    wt,_=local(a);v=np.array(read(REP/'Team_Main60-sleeve-proposal.json')['offset_m'])
    assert np.linalg.norm(v)<.024
    extra=wt[:,None]*v
    selected=wt>1.e-12
    assert list(np.unique(a.s.z[selected]))==['upper_r']
    assert not np.any(selected&orig['mask'])
    edited=orig['offset']+extra
    src={k:orig[k]for k in orig.files}
    src['offset']=edited.astype(orig['offset'].dtype)
    path=DST/'Apron.npz';np.savez(path,**src)
    for k in src:
        assert np.array_equal(src[k],np.load(path)[k])
        if k!='offset':assert np.array_equal(orig[k],np.load(path)[k])
    phases={}
    for tag in ['Team_Main60','Team_Main30']:
        if tag!='Team_Main60':a=Aperture(tag)
        hits,samples=evaluate(a,wt,v)
        assert len(hits)==0 and not any(count>0 for i,count,t,dist in samples)
        phases[tag]=dict(inside_ticks=sum(1 for x in a.reel.rows if x['LensIndex']==0),rim_edges=len(a.rim),observed=hits,critical=samples)
    save(DST/'Sleeve.json',dict(source=sha(neutral),target=sha(path),offset_local_m=v.tolist(),largest_mm=1000.*np.linalg.norm(v),changed=int(selected.sum()),where='upper_r',probes=phases))
if __name__=='__main__':prepare()
