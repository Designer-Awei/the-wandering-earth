from b4_fit import *
from b4_lower import *
def fit(dx=.013,x0=None):
    s=sampled(dx,tuple(GROUPS[:2]),('calf_l','boot_l'))
    f=getfield('Pedestal')
    seed=np.array([13.4,57.7,-18.55,-18.9,1.3,.045])
    scale=np.array([1.6,1.25,1.4,4.8,5.,.09])
    lo=[10.9,56.,-21.,-25.,-6.,-.04]
    hi=[16.3,61.,-15.5,-6.,9.,.245]
    anchors=[]
    heel=(s.z=='boot_l')&(s.v[:,1]>.014)
    toe=(s.z=='boot_l')&(s.v[:,1]<-.066)
    for tilt in (0.,.58,1.):
        T=np.eye(4);T[:3,:3]=m.RX(m.rad(13.5*tilt));T=T@location('Pedestal')
        anchors.append((tilt,T))
    def obj(x,report=False):
        terms=[(x-seed)/scale]
        for tilt,T in anchors:
            p=seating();seated_legs(p,x,tilt);p.finish()
            v=s.pose(p)
            d=f.query(v,T)*1000.
            terms.extend([np.minimum(d-.96,0.)*.54,np.array([(d[heel].min()-1.45)/1.75,(d[toe].min()-1.65)/2.1,max(0.,p.pos['calf_l'][0]-.134)*80.0])])
            if report:
                i=d.argmin();print('tilt',tilt,'min/heel/toe',np.round([d[i],d[heel].min(),d[toe].min()],2),'knee',np.round(p.pos['calf_l']*100*SWAP,1),'point',np.round(v[i]*100*SWAP,1))
        return np.concatenate(terms)
    def jac(x):
        f=obj(x);samples=[]
        for j in range(len(x)):
            dx=np.zeros(len(x));dx[j]=.01*scale[j]
            samples.append((obj(x+dx)-f)/dx[j])
        return np.stack(samples,1)
    sol=optimize.least_squares(obj,seed if x0 is None else x0,jac=jac,bounds=(lo,hi),x_scale=scale,max_nfev=35,ftol=2e-5)
    print('boots',np.round(sol.x,4),sol.cost,sol.nfev,flush=True);obj(sol.x,True)
    return sol.x
if __name__=='__main__':
    x=fit(.013)
    x=fit(.007,x)
    save(REP/'Boots.json',x.tolist())

