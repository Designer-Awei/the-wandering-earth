"""Build a periodic numeric volume for the lift's real-time cloud integrator.

The PNG is lossless transport for Unreal's native UVolumeTexture importer.
No slice is referenced by a plane or used to display a cloud.
Run with Python 3, NumPy and SciPy on the content authoring machine.
"""
from pathlib import Path
from itertools import product
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter,spline_filter
from scipy.spatial import cKDTree
import zlib,struct
ROOT=Path(__file__).resolve().parents[2]/'Resources/Textures/ENV'
SIZE=256

def write_data(path,arr):
    def chunk(k,buf):
        return struct.pack('>I',len(buf))+k+buf+struct.pack('>I',zlib.crc32(k+buf))
    h,w,d=arr.shape
    assert d==4 and arr.dtype==np.uint8
    # Horizontal differencing in each channel is lossless.
    scan=np.zeros((h,1+w*d),dtype=np.uint8)
    scan[:,0]=1
    scan[:,1:5]=arr[:,0,:]
    scan[:,5:]=(arr[:,1:]-arr[:,:-1]).reshape(h,-1)
    header=struct.pack('>IIBBBBB',w,h,8,6,0,0,0)
    path.write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(scan.tobytes(),3))+chunk(b'IEND',b''))

def normalise(x):
    return ((x-np.mean(x))/max(np.std(x),1.e-6)).astype('f')

def build():
    rand=np.random.default_rng(604703)
    n=128
    coords=np.indices((n,n,n),dtype='f')/n
    def potential(freq):
        v=rand.standard_normal((freq,)*3,dtype='f')
        return normalise(map_coordinates(v,coords*freq,mode='grid-wrap',order=3))
    # Solenoidal advection bends the cells without obvious radial or axial seams.
    psi=[potential(4)+.242*potential(8) for _ in range(3)]
    def diff(i,j):return np.roll(psi[i],1,axis=j)-np.roll(psi[i],-1,axis=j)
    curl=np.array([normalise(diff((k+2)%3,(k+1)%3)-diff((k+1)%3,(k+2)%3)) for k in range(3)])
    def cells(k):
        p=(np.indices((k,k,k),dtype='f').reshape(3,-1).T+rand.uniform(.041,.959,(k**3,3)))/k
        q=cKDTree(p,boxsize=1.)
        dist=q.query((coords+.0108*curl).reshape(3,-1).T%1,workers=6)[0]
        return normalise(-dist.reshape((n,n,n)))
    low,mid,tiny=[cells(k) for k in (5,11,24)]
    macro=normalise(.81*potential(4)+.394*potential(8)+.19*potential(16)+.098*potential(32))
    octaves=normalise(.631*low+.337*mid+.19*tiny)
    cells2=normalise(mid+.50*tiny+.317*potential(38))
    detail=normalise(.641*potential(19)+.36*potential(38)+.251*potential(64)+.19*tiny)
    # R drives billowing coverage, G and B are independent erosion scales,
    # A is a signed turbulent displacement, not an opacity channel.
    sources=(normalise(.816*macro+.652*octaves),cells2,detail,normalise(.81*potential(6)+.524*low+.25*potential(14)))
    output=np.empty((SIZE,SIZE,SIZE,4),dtype=np.uint8)
    for c,src in enumerate(sources):
        spline=spline_filter(src,order=3,mode='grid-wrap',output='f')
        for iz in range(0,SIZE,16):
            grid=np.indices((16,SIZE,SIZE),dtype='f')
            grid[0]+=iz
            grid=(grid+.5)*(n/SIZE)
            delta=np.array([map_coordinates(component,grid,mode='grid-wrap',order=1) for component in curl])
            p=grid+delta*(1.185 if c==0 else .647)
            v=map_coordinates(spline,p,mode='grid-wrap',prefilter=False,order=3)
            output[iz:iz+16,:,:,c]=np.clip(127.5+v*45.,0,255).round().astype(np.uint8)
        print('cloud voxels',c,output[:,:,:,c].mean(),flush=True)
    # Engine slices run in positive Z from left to right, then top to bottom.
    transport=output.reshape(16,16,SIZE,SIZE,4).transpose(0,2,1,3,4).reshape(SIZE*16,SIZE*16,4)
    write_data(ROOT/'T_LFT_Convection.png',transport)
    print('Complete: native 256 x 256 x 256 x RGBA')

if __name__=='__main__':
    build()
