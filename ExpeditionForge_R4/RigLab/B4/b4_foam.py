"""Envelope of the seat's narrow stitched side pads. Fitted independently of the front of the harness."""
from b4_cushion import *
def candidate(zero=.0):
    s=sampled(0.,('SM_PS_Yoke',))
    p=refpose()
    v=s.pose(p)
    fit=pressback(v,True)
    X,y,z=(fit*100.*SWAP).T
    rib=gate(abs(X),9.,12.,17.9,21.5)*gate(z,43.,53.,74.,81.)*r(y,5.2,.54)
    fit[:,1]-=rib*zero*.01
    d=inverse(s,p,fit-v)
    return d
if __name__=='__main__':
    s=sampled(0.,('SM_PS_Yoke',))
    a=candidate(0.)
    orig=np.load(SRC/'Bib.npz')
    print('initial witness error',np.max(abs(a-orig['d'])))
    d=candidate(2.4)
    np.savez(SRC/'Foam.npz',v=s.v,d=d)
    print('changed',int((np.linalg.norm(d-a,axis=1)>.0001).sum()))
