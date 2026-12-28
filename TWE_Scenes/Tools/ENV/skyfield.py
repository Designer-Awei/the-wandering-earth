"""Random lattice for a compact trilinear 3D sample in one two-channel lookup."""
from fields import store, np
def cellular():
    rng=np.random.default_rng(9127065)
    layer=rng.uniform(0.,1.,size=(256,256))
    store('LFT_Cellular_Mask',layer,np.roll(layer,(-17,-37),axis=(0,1)),np.zeros_like(layer))
if __name__=='__main__':cellular()
