"""Calibrate one side of seated arm mechanics. Solvers use native scale and original parent lengths."""
from b4_fit import *
from b4_hand import *
def handkey(k,n):
    if k.startswith(('Grip','Rest')):k+='_'+n
    return np.asarray(read(REP/(k+'.json')))
def testpose(name,params,n='l',h=1.,hip=.108,z=.162,lean=5.,pitch=3.):
    p=start((0.,-hip,z),lean=lean,pitch=pitch)
    legs(p)
    for hand in m.SIDE:
        v=handkey(name,hand)
        target=latch(hand,h)if name.startswith('Grip')else None
        reach,lift,e=params
        anatom(p,hand,handvector(hand,v,target),[e,11.,43.],m.rad(reach),m.rad(lift))
    return p.finish()
def solve(name,u,n='l',h=1.,q=.022,details=True):
    parked=not name.startswith('Grip')
    s=sampled(q,tuple(GROUPS[:2]),('fore_'+n,'upper_'+n))
    ss=s.z=='upper_'+n
    elbow='lowerarm_'+n
    shoulder='upperarm_'+n
    f0=field0=getfield('Gimbal')
    f1=getfield('LiftBar')
    m1=location('LiftBar',closed=True)
    def obj(a,display=False):
        p=testpose(name,a,n,h,lean=5. if parked else 6.3)
        w=s.pose(p)
        arm=p.pos[elbow]*SWAP*100
        scap=p.pos[shoulder]*SWAP*100
        bend=p.info['wrist_bend_'+n]
        seat=f0.query(w)*1000.
        bar=f1.query(w,m1)*1000. if parked else np.array([100.])
        # Keep elbow out of the pressure suit's torso and preserve a natural scapular angle.
        inner=np.hypot(w[:,0]*.965,(w[:,1]+.118)*1.15)
        contra=(inner-.164)*1000.+np.maximum((w[:,2]-.547)*1740.,0.)
        out=[(a-[26.,-5.,31. if parked else 42.])/[27.,20.,9.],
             np.array([max(28.-arm[0]*m.SIDE[n],0.)/2.,max(6.-arm[1],0.)/1.5,max(39.-arm[2],0.)/1.2,max(bend-32.,0.)/4.,max(14.2-abs(scap[0]),0.)/1.6,max(62.-scap[2],0.)/2.])]
        for d,lim,pad in [(seat,1.4,7.),(bar,1.4,9.),(contra,0.,13.)]:
            out.extend((np.minimum(d-lim,0.)/(pad*4.),np.array([min(d.min()-lim,0.)/pad])))
        if display:
            print(name,'h',round(h,2),np.round(a,2),'clav/elbow',scap.round(1),arm.round(1),'bend',round(bend,1),'seat/bar/self',np.round([seat.min(),bar.min(),contra.min()],1),'cost',round(np.sum(np.concatenate(out)**2),2),flush=True)
        return np.concatenate(out)
    def jac(x):
        f=obj(x);out=[]
        for j,step in enumerate((.076,.076,.046)):
            e=np.zeros(3);e[j]=step;out.append((obj(x+e)-f)/step)
        return np.stack(out,1)
    lo=[-12.,-44.,20.];hi=[74.,24.,53.]
    z=optimize.least_squares(obj,u,jac=jac,bounds=(lo,hi),max_nfev=35,ftol=4.e-5,xtol=1.e-5,x_scale=[16,12,9])
    if details:obj(z.x,True)
    return z.x
if __name__=='__main__':
    for name in ['Ahead336','Ahead360','Ahead381']:
        for u in ([29.,-15.,27.],[24.,-30.,34.],[49.,-12.,32.]):solve(name,u)
    for h in [0.,.5,1.]:
        solve('Grip2',[29.,-3.,40.],h=h)

