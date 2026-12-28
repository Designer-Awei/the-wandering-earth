from ps_thread import *
def run():
    report={}
    for s in (BODY,BODY+'_FP'):
        a=load(s,u.SkeletalMesh)
        slots=get(a,'materials');info=[]
        for mat in slots:
            m=get(mat,'material_interface')
            k=str(get(mat,'material_slot_name'))
            info.append([k,m.get_path_name() if m else '-',bool(isinstance(m,u.Material) and get(m,'used_with_skeletal_mesh'))])
        report[s]=info
        log('CHECK '+s+str(info[:3]))
        if ARG=='strict':assert all(r[1]==MAT+'/M_'+r[0]+'.M_'+r[0] and r[2] for r in info),info
    return report