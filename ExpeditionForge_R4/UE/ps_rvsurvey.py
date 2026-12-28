"""Bounds/pivots for the authored geometry. Read only."""
from journeyset import *
def run():
    out={}
    for key,which in [('LFT','TransferCable PressureFerry Suspension Bridle Cradle Skywalk ServiceBay Sled Umbilical QuayFrame Latch Rail Shoe LiftHouse Coupling Apron Mooring Exchange Pier Stay Ribbon'),('ORB','Warren Struts Dock Kit0 Kit1 Wing Anchorage Bearing Neck Rim Propulsion Umbilical Interlock CollectorArc Manifold0 Manifold1 Louver')]:
        for suffix in which.split():
            try:mesh=load(path(key,suffix))
            except AssertionError:continue
            b=mesh.get_bounding_box()
            out[key+'_'+suffix]=dict(low=xyz(b.min),high=xyz(b.max),slots=[str(get(x,'material_slot_name'))for x in get(mesh,'static_materials')])
    return out
