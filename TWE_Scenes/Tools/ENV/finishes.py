"""UE-only material instance variants. No duplication of the observational texture sets."""
from copy import deepcopy
def variants(palette):
    def branch(source,key,scalar=None,vector=None,**overrides):
        if source not in palette:return
        d=deepcopy(palette[source])
        if scalar:d.setdefault('scalar',{}).update(scalar)
        if vector:d.setdefault('vector',{}).update(vector)
        d.update(overrides)
        palette[key]=d
    # Observer in the shadow of the station, illuminated by diffuse Earthshine.
    lit=(.218,-.866,.541)
    branch('Terra','ForwardTerra',{'SeaGain':1.378},{'Sun':lit})
    branch('Cirrus','ForwardCirrus',{'Coverage':1.107},{'Sun':lit})
    branch('Atmos','ForwardAtmos',{'Limb':.914,'Arc':.079},{'Sun':lit})
    branch('Jove','ForwardJove',{'Flux':1.311,'Storm':.12},{'Sun':(.508,-.788,.317)})
    branch('Aerosol','ForwardAerosol',{'Limb':.536},{'Sun':(.508,-.788,.317)})
    branch('Field','ForwardField',{'StarPower':1.753,'Night':.628},{'Sun':(.361,-.824,.415)})
    branch('Transfer','Foam',{'Power':1.776,'Drift':-.00078})
    branch('TransferThin','Wisp',{'Power':.824,'Drift':-.00171})
    # Spacecraft metals have scuff marks, no ice. Keep snow coating on ICE instances.
    for key,(wear,rough,metal) in {
        'White':(.344,.429,.161),'IcePaint':(.439,.447,.271),'Alloy':(.428,.329,.791),
        'Orange':(.297,.481,.327),'Rescue':(.447,.378,.317),'Rubber':(.345,.765,.003),
        'Lead':(.472,.364,.671),'Ochre':(.436,.388,.267),'Nickel':(.251,.248,.827)
    }.items():
        branch(key,'Cabin'+key,ice=0.,wear=wear,rough=rough,metal=metal)
    for key,k in [('Day',3.1),('Warm',1.661),('Float',1.994),('Cold',3.114),('Honey',1.84),('Green',1.134),('Panel',.85),('Lamp',1.717)]:
        branch(key,'Cabin'+key,emit=k)
