from b4_cushion import *
def inspect(s,p,q,fit):
    v=s.pose(p);w=deform(s,p,fit,q)
    tri=s.t;counts=np.zeros(7);worst=[]
    for t in np.array_split(tri,len(tri)//60000+1):
        a,b=v[t],w[t]
        ca=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);cb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
        ea=np.linalg.norm(a[:,[1,2,0]]-a,axis=2);eb=np.linalg.norm(b[:,[1,2,0]]-b,axis=2)
        da=np.linalg.norm(ca,axis=1);db=np.linalg.norm(cb,axis=1)
        meaningful=da>.00000040
        angle=np.einsum('ij,ij->i',ca,cb)/(da*db+1e-23)
        ratio=db/(da+1.e-21)
        bad=meaningful&(angle<0.)
        counts+=np.asarray([len(a),sum(meaningful),sum(bad),sum((ratio<.02)&meaningful),sum((ratio>5.)&meaningful),sum(np.max(eb-ea,axis=1)>.008),sum(np.max(eb-ea,axis=1)>.024)])
        j=(eb-ea).max(1).argmax()
        worst.append((float((eb-ea)[j].max()*1000.),np.round(w[t[j]].mean(0)*SWAP*100.,2).tolist()))
    print('faces n,visible,turn>90,ratio<.02,ratio>5,edge plus 8mm,edge plus 24mm',counts.astype(int).tolist(),'worst',max(worst),flush=True)
    return w
def savecoat():
    s=sampled(0.,tuple(GROUPS[:2]))
    data=cage(s)
    np.savez(SRC/'Cushions.npz',v=s.v,**data)
    print('source',len(s.v),len(s.t),flush=True)
    for i,h,parked in [(327,1.,True),(410,1.,True),(190,0.,False),(293,1.,False)]:
        print('frame',i,flush=True)
        road=baseline_rows()[i];t=road['Tilt']
        p=refpose(parked,h,t)
        v=inspect(s,p,(1.-t,t,float(parked)),data)
        fitreport(s,p,v,road)
def bib():
    s=sampled(0.,('SM_PS_Yoke',))
    p=refpose()
    v=s.pose(p)
    fit=pressback(v,True)
    data=inverse(s,p,fit-v)
    np.savez(SRC/'Bib.npz',v=s.v,d=data)
    for lean in (4.6,5.7,6.82,7.7):
        pp=refpose(lean=lean)
        w=s.pose(pp)+data@pp.orient['spine_03'].T
        print('vest',lean,'min',round(getfield('Gimbal').query(w).min()*1000.,2),flush=True)
if __name__=='__main__':savecoat();bib()

