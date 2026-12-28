from handholds import *
import grasp
def room(x,cen,R,r):
    u=x[...,0]-cen[0];a=x[...,1]-cen[1];q=x[...,2]-cen[2]
    radial=np.sqrt((R-q)**2+a*a)
    # Torus, rolled metal lip and the leather seam on the supplied scene yoke.
    def rect(h,v):
        return np.sqrt(np.maximum(h,0.)**2+np.maximum(v,0.)**2)+np.minimum(np.maximum(h,v),0.)
    return np.minimum(np.sqrt(u*u+(radial-R)**2)-r,
        np.minimum(rect(abs(u+6.)-7.,abs(radial-211.5)-4.5),rect(abs(u+14.)-1.1,abs(radial-218.)-3.96)))
grasp.signed=room
grasp.solve(236,23,str(WORK/'Data/DriverCollar'),GLOVE)
