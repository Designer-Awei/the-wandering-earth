"""Interior projection. Hands, cuffs, boots, zip and lap details remain the SH Arctic's own surfaces.
The hidden shoulder follows the forearm out of the field of view to avoid exposing cut edges at deep elbow flexion."""
from b4_cushion import *
from b4_motion import pull
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)
def swing(v,a,b):
    axis=unit(np.cross(a,b));c=float(np.dot(a,b));ang=math.acos(np.clip(c,-1.,1.));K=np.cross(np.eye(3),axis)
    return v@(np.eye(3)+K*math.sin(ang)+K@K*(1.-math.cos(ang))).T
def apron():
    s=sampled(0.,tuple(GROUPS[:2]))
    D0=np.load(SRC/'Cushions.npz');shape={k:D0[k]for k in ('CabinLap','CabinTilt','CabinBrace')}
    assert np.max(abs(s.v-D0['v']))<.000002
    p=pull(.46)
    X,y,z=s.v.T;x=abs(X)
    # Taper the outer chest panel below the interior lens using the suit's own sewn layers.
    height=np.clip((z-1.046)/.3,0.,1.)
    w=height*r(x,.262,.231)
    shift=np.stack([-X*.12*w,.313*w*np.power(height,.18),-.122*w],1)
    lining=r(-y,.006,.084)*r(z,.967,1.070)*r(z,1.352,1.267)*(s.part==0)*r(x,.227,.16)
    shift[:,2]-=.044*lining
    shift[:,1]+=.009*lining
    # Preserve the front and side pressure ribs in a continuous strip around the lower belly.
    mask=(z>1.346)|((x>=.233)&(z>1.084))
    shift[mask]=0.
    local=inverse(s,p,shift)
    weights=np.zeros(len(x),'f')
    for side,h in m.SIDE.items():
        shoulder,elbow,wrist=[REST[BONES.index(k+'_'+side)]for k in ('upperarm','lowerarm','hand')]
        A=unit(shoulder-elbow);B=unit(elbow-wrist);M=unit(A+B)
        fore=(s.v-elbow)@M
        # Replace the bend inside the projection with the same fabric laid in line with the lower arm.
        arm=np.isin(s.z,('hand_'+side,'fore_'+side,'upper_'+side))
        chosen=arm&(fore<.172)
        mask[chosen]=False
        u=(s.v-elbow)@A
        q=np.clip((fore+.051)/.135,0.,1.)
        q=q*q*(3.-2.*q)
        q[~chosen]=0.
        start=s.v-elbow;delta=swing(start,A,B)-start
        delta+=(np.maximum(u,0.)*.41)[:,None]*B
        local[chosen]=delta[chosen]*q[chosen,None]
        lock=r(fore,-.127,-.043)*chosen
        weights+=lock*h
        for k in shape:shape[k][chosen]*=(1.-lock[chosen,None])
    # Only the unseen end of the near-camera right sleeve changes. Keep all three live morph deltas.
    # The turn off the seat passes within 38 mm of the lens with the project near plane at 16.5 mm.
    e0,w0=[REST[BONES.index(k+'_r')]for k in ('lowerarm','hand')]
    axis=unit(e0-w0)
    arc=(s.v+local-e0)@axis
    u=np.clip((arc-.094)/.167,0.,1.)
    weight=u*u*(3.-2.*u)*(weights<-.9999)*(s.z=='upper_r')
    local[:]=(local+weight[:,None]*np.array([0.0055865584229662715, 0.007741099082148992, -0.021030942525408425])).astype(local.dtype)
    assert abs(local[np.isin(s.z,['hand_l','hand_r'])]).max()<1.e-6
    print('weights',weights.min(),weights.max(),int((abs(weights)>.00001).sum()),flush=True)
    np.savez(SRC/'Apron.npz',v=s.v,mask=mask,offset=local,fore=weights,**shape)
    print('Lens',len(s.v)-mask.sum(),'max offset cm',np.round(np.percentile(np.linalg.norm(local,axis=1)*100.,[95,99,100]),3))
if __name__=='__main__':apron()
