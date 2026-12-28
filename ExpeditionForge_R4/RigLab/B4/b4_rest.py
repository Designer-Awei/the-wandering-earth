"""Find a comfortable light grip across the rib on each 07A side rest."""
from b4_grip import *
def support_fit(n='l',dx=.0055,x0=None,refine=False,ahead=0.,height=0.):
    hand=Hand(n,dx);h=m.SIDE[n]
    seed=post(n)
    seed[:6]=[35.7,31.2,36.8,1.7,6.7,1.8]
    seed[22:]=[0.,10.,-3.,-9.,14.]
    scale=np.array([1.9,1.85,1.6,9.,16.,16.,*([4.,11.,16.,14.]*4),12.,19.,16.,14.,16.])
    lo=np.array([33.0,25.,34.4,-10.,-5.,-28.,*([-5.,0.,2.,0.]*3),-11.,0.,1.,1.,-17.,-25.,-35.,-48.,-18.])
    hi=np.array([39.,37.,42.,16.,26.,29.,*([9.,60.,65.,50.]*4),39.,53.,22.,28.,42.]);hi[6]=12.
    groups=[np.concatenate(hand.byJoint[i:i+2])for i in (2,5,8,11,14)]
    tips=[hand.byJoint[i]for i in (3,6,9,12,15)]
    objects=['Gimbal','SuitInertiaReel','LiftBar']
    fs=[(getfield(k),location(k,closed=True))for k in objects]
    def objective(x):
        v=hand.at(x)
        d,other,bar=[f.query(v,M)*1000. for f,M in fs]
        center=np.asarray([v[j].mean(0)for j in tips])*np.array([h,-1.,1.])*100.
        rr=np.array([d[g].min()for g in groups])
        ss=np.array([d[g].min()for g in hand.byDigit])
        palm=d[hand.byJoint[0]].min()
        pieces=[(seed-x)/scale,(rr-[1.35,1.3,2.7,8.,2.3])/[2.5,2.5,3.,7.,3.8],(ss-[1.1,1.1,1.6,4.,1.4])/[1.8,1.7,1.9,4.,1.6],np.array([(palm-1.45)/1.3]),np.minimum(d-1.15,0.),np.minimum(other-3.,0.)*.68,np.minimum(bar-4.,0.)*.83]
        goal=np.array([[32.9,44.,29.5],[35.2,44.,28.2],[37.7,43.6,29.0],[40.7,42.,30.7],[29.4,38.8,34.3]])
        pieces.append(((center-goal)/[2.7,2.6,3.7]).ravel())
        for j in range(3):
            a,b=groups[j],groups[j+1]
            narrow=spatial.cKDTree(v[a]).query(v[b])[0]
            pieces.append(np.minimum(narrow*1000.-.75,0.)*.82)
        return np.concatenate(pieces)
    if ahead:
        lo[1]=ahead;hi[1]=ahead+2.6;hi[3]=39.;lo[4]=-9.;seed[1]=ahead+.35;seed[3]=16.;seed[7:21:4]+=17.;seed[8:22:4]+=23.;seed[9:22:4]+=11.;seed[5]=-12.;seed[2]=37.5
    if height:
        lo[2]=height;seed[2]=height+.12
    if x0 is None:x0=seed.copy()
    def jac(x):
        f=objective(x);samples=[]
        for j in range(len(x)):
            dx=np.zeros(len(x));dx[j]=(.002 if refine else .007)*scale[j]
            samples.append((objective(x+dx)-f)/dx[j])
        return np.stack(samples,1)
    solve=optimize.least_squares(objective,x0,jac=jac,x_scale=scale,bounds=(lo,hi),ftol=1e-5,xtol=2e-5,max_nfev=63 if not refine else 26)
    x=solve.x
    print('rest',n,'step',dx,'cost',round(solve.cost,3),'iter',solve.nfev,'status',solve.status,'params',np.round(x,2),flush=True)
    return x
if __name__=='__main__':
    left=None
    for n in ('l','r'):
        x=support_fit(n,.0055,left)
        save(REP/('Rest0_'+n+'.json'),x.tolist())
        x=support_fit(n,.002,x,True)
        save(REP/('Rest1_'+n+'.json'),x.tolist())
        hand=Hand(n,.001);v=hand.at(x);d=getfield('Gimbal').query(v)*1000
        if n=='l':left=x
        print('close',n,d.min(),[round(float(d[g].min()),2)for g in [hand.byJoint[0],*hand.byDigit]],flush=True)

