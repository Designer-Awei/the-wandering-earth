"""Reproducible local distance fields for automatic fitting on native, unscaled LOD0 solids.
Use coarse grids to optimize, then verify exact triangulated contacts separately in Blender.
"""
from b4_numeric import *
from b4_sections import densify
from time import monotonic
GRID=GEO/'Fields';GRID.mkdir(exist_ok=True)
def generate(n,dx):
    st=monotonic()
    v,t,mi,slots=part(n)
    origin=np.floor((v.min(0)-.009)/dx)*dx
    top=np.ceil((v.max(0)+.009)/dx)*dx
    dims=np.rint((top-origin)/dx).astype(int)+1
    occ=np.zeros(dims,bool)
    cloud=densify(v,t,dx*1.38)
    for a in np.array_split(cloud,max(1,len(cloud)//100000)):
        ix=np.rint((a-origin)/dx).astype('i')
        occ[tuple(ix.T)]=True
    del cloud
    # Axis slices of each face can create one-sample gaps along perfectly straight edges.
    # Dilation, flood and matching erosion leave a conservative, roughly half-voxel tolerance.
    cross=ndimage.generate_binary_structure(3,1)
    expanded=ndimage.binary_dilation(occ,structure=cross)
    filled=ndimage.binary_fill_holes(expanded)
    solid=ndimage.binary_erosion(filled,structure=cross)|occ
    counts=[int(q.sum())for q in (occ,expanded,filled,solid)]
    # Shell orientation is immaterial. Cut SDF to local influence radius for storage.
    dist=ndimage.distance_transform_edt(~solid).astype('f')
    cmb=ndimage.distance_transform_edt(solid).astype('f')
    dist-=cmb
    # Approximated metric zero is at occupied sample centres.
    dist+=solid
    path=GRID/(n+'.npz')
    np.savez_compressed(path,step=dx,origin=origin,grid=np.clip(dist*dx*1.e4,-32766,32766).round().astype('i2'))
    print(n,dims.tolist(),counts,round(path.stat().st_size/1e6,2),round(monotonic()-st,2),flush=True)
class Field:
    def __init__(self,n):
        self.name=n
        d=np.load(GRID/(n+'.npz'))
        self.step=float(d['step']);self.origin=d['origin'];self.grid=d['grid'].astype('f')*.0001
        self.limit=np.array(self.grid.shape)-1
    def query(self,pts,M=None):
        if len(pts)==0:return np.empty(0)
        if M is not None:pts=apply(np.linalg.inv(M),pts)
        xyz=(pts-self.origin)/self.step
        x=xyz.clip(0,self.limit)
        d=ndimage.map_coordinates(self.grid,x.T,order=1,mode='nearest',prefilter=False)
        return d+np.sqrt(np.einsum('ij,ij->i',xyz-x,xyz-x))*self.step
    def at(self,pt,M=None):return float(self.query(np.asarray(pt)[None],M)[0])
@functools.cache
def field(n):return Field(n)
FITS={'Gimbal':.004,'LiftBar':.003,'SuitLatchL':.0008,'SuitLatchR':.0008,'SuitTapeL':.00075,'SuitConfirmed':.00065,'SuitInertiaReel':.0025,'SeatTag':.004,'Pedestal':.004}
if __name__=='__main__':
    for k in (sys.argv[1:]or FITS):generate(k,FITS[k])

