"""SH Arctic V2.1 planar cap UV repair. Restrict to the existing 70-bone suit. """
import numpy as np
def update(data):
    x=data['v'].astype('d')*100.
    z=x[data['t']]
    n=np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0])
    n/=np.linalg.norm(n,axis=1)[:,None]
    source=data['uv'];uv=source.copy()
    a=source[:,1]-source[:,0];b=source[:,2]-source[:,0]
    flat=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1e-15
    assert int(flat.sum())==8568
    tags={str(data['slots'][k]):int(sum(flat&(data['L']==k))) for k in np.unique(data['L'][flat])}
    info={'kind':'SH cylindrical wrist trim endcaps','texel_scale_cm':.0453,'counts':tags,'endcaps':{}}
    for i in (-1,1):
        mask=(z[:,0,1]*i>0.)&flat
        vec=n[mask]
        u=np.linalg.eigh(vec.T@vec)[1][:,2]
        if u[0]<0.:u=-u
        alignment=np.abs(vec@u)
        assert alignment.min()>.9999
        # Project on the actual cut plane. Positive and negative sides get
        # consistent tangent handedness and identical material texel density.
        v=np.cross((0.,0.,1.),u);v/=np.linalg.norm(v)
        w=np.cross(u,v)
        center=z[mask].mean((0,1));q=z[mask]-center
        uv[mask,:,0]=.499+(q@v)*np.sign(vec@u)[:,None]*.0453
        uv[mask,:,1]=.497+(q@w)*.0453
        info['endcaps'][str(i)]={'faces':int(sum(mask)),'axis':u.tolist(),'alignment_min':float(alignment.min())}
    assert np.array_equal(uv[~flat],source[~flat])
    def nonzero(t):
        a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];area=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
        return int(sum(area<1.e-15))
    info['collapsed_fp32']=nonzero(uv[flat])
    info['collapsed_fp16']=nonzero(uv[flat].astype('e').astype('f'))
    assert not info['collapsed_fp32']
    data['uv']=uv
    return info
