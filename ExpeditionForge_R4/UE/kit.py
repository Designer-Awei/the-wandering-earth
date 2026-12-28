from sector import *
from ps_models import MAT
MODELS0={'Jet':'FlightPack','Crown':'Comms','Yoke':'Harness'}
def pieces(bp,hostile=False):
    for source,name in MODELS0.items():
        c=prop(bp,name,{'Crown':'CutVisor','Yoke':'CutBib','Jet':'CutPack'}[source] if hostile else source)
        props(c,cast_hidden_shadow=False)
def fit(body,hostile=False):
    props(body,override_materials=[])
    if hostile:
        from ps_cutanim import D17,D17_MESH
        body.set_skeletal_mesh_asset(load(D17_MESH))
        body.set_anim_instance_class(cl(D17))
def connections(parent='Mesh',hostile=False):
    out=[];data=read(B/'Data/FlightSockets.json')
    for k,name in MODELS0.items():
        d=data[k];out.extend(attachat(name,parent,d['socket'],d['at'],d['rot']))
        out+= [tint(name,vector(1.,.018,.006)if hostile else vector(.036,.73,.89)),mat(name,'Power',3.65 if hostile else 2.089)]
    return out
def show(when,space=None):
    return [visible(n,when if n!='FlightPack'else both(when,space if space is not None else both(me('InSpace'),ne(me('SiteId'),2))))for n in MODELS0.values()]
