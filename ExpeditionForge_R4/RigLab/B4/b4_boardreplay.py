"""Prepare an explicitly marked authoring replay for a revised Board take."""
from b4_boardfit import *
def replay(key):
    t=Test(key)
    src=np.load(DST/'Board.npz');old=np.load(Q/'Corrections/Before/Actions/Board.npz')
    keep=np.maximum(np.max(abs(src['T']-old['T']),axis=(0,2)),np.max(abs(src['U']-old['U']),axis=(0,2,3)))>1.e-9
    assert int(keep.sum())==8 and all(str(k).endswith('_l')for k in np.asarray(BONES)[keep])
    assert all(np.array_equal(src[k][[0,-1]],old[k][[0,-1]]) for k in ('U','T'))
    v=[];r=[]
    for i,(T,U,h) in t.replay():
        a,b,c=t.live.at(i);a[keep]=T[keep];b[keep]=U[keep]
        v.append(a);r.append(b)
    np.savez(DST/(key+'.npz'),T=np.array(v),U=np.array(r),ix=np.asarray(t.ix))
    print(key,len(v),np.asarray(BONES)[keep],flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]or ['Team_Main30','Team_Main60','pose60']:replay(k)
