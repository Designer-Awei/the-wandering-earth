from b4_numeric import *
from b4_motion import *
def inspect(k,rows):
    X=np.stack([[p.pos[n]for n in BONES]for p in rows]);U=np.stack([[p.orient[n]for n in BONES]for p in rows])
    T=np.stack([np.einsum('nji,njk->nik',U[:,BONES.index(PAR[n])],U[:,i])if PAR[n]else U[:,i]for i,n in enumerate(BONES)],axis=1)
    angles=np.degrees(np.arccos(np.clip(.5*(np.sum(T[1:]*T[:-1],axis=(2,3))-1.),-1.,1.)))
    idx=angles.argmax(1);value=angles.max(1)
    bends=max((p.info.get('wrist_bend_'+h,0.),i,h)for i,p in enumerate(rows)for h in m.SIDE)
    err=max((abs(d),i,b)for i,p in enumerate(rows)for b,d in p.err.items())
    rate=np.linalg.norm(np.diff(X,axis=0),axis=2)*100.
    i,j=np.unravel_index(rate.argmax(),rate.shape)
    order=np.argsort(value)[::-1][:5]
    print(k,'max rel',[(int(i),BONES[idx[i]],round(float(value[i]),1))for i in order],'bend',np.round(bends[0],1),bends[1:],'err',np.round(err[0]*100.,1),err[1:],'speed cm/f',round(rate[i,j],1),i,BONES[j],flush=True)
    np.savez(SRC/(k+'.npz'),U=U,T=X)
    return [rows[0],rows[-1]]
if __name__=='__main__':
    keys=sys.argv[1:]or list(TIMING)
    reports={k:inspect(k,series(k))for k in keys}
    for key,i,f in zip(keys,keys[1:],range(len(keys)-1)):
        a=reports[key][1];b=reports[i][0]
        print('joint',key,i,max(np.linalg.norm(a.pos[n]-b.pos[n])*1000 for n in BONES))

