from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

import collections
def report(d):
    assert SITE=='game'
    prior=read(L/'DeliveredLens.json')
    used=collections.defaultdict(list)
    for k,v in prior['actual'].items():
        for name in set(v['slots']):
            if name:used[name.split('.')[0]].append(k.split('/')[0])
    records={}
    for name,actors in used.items():
        if not name.startswith('/Game'):continue
        mat=asset(name)
        if not isinstance(mat,u.MaterialInterface):continue
        src=mat.get_base_material()
        fields={}
        for key in ['blend_mode','material_domain','shading_model','translucency_pass','is_sky','two_sided','output_translucent_velocity','disable_depth_test','translucency_lighting_mode','enable_responsive_aa','use_material_attributes','allow_custom_depth_writes']:
            try:fields[key]=str(get(src,key))
            except Exception:pass
        records[name]=dict(src=path(src),actors=actors,traits=fields)
    d['list']=records
    stamp('Count '+str(len(records)))
run(report)

