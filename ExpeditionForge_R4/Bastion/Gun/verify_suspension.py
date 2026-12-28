"""Independent sleeve, carriage and shot-envelope tests. Does not write outside GripV3."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from phase_check import *
pin(2)
def rig():
    out=read(OUT/'Manifest.json')
    nodes={k:Shape(k)for k in ('Cockpit','Handles','Gloves','Pitch','Slide')}
    # Use actual exported vertices and triangle index blocks for the two
    # geometries which reject sub-threshold raw bevel fragments.
    for name,s in nodes.items():
        key='BG'+name
        e=s.v[s.t].astype('f');r=np.roll(e,-1,axis=1)-e
        a=np.linalg.norm(np.cross(r[:,0],r[:,1]),axis=1)
        mask=(a>=1e-4)&(a>=.00035*np.linalg.norm(r,axis=2).max(1))
        if (~mask).any():
            s.t=s.t[mask];s.p=s.p[mask];s.x=s.x[mask]
        # The manifest is refreshed by the exporter after geometry validation.
        if key in out:
            if len(s.t)!=out[key]['triangles']:print(key,'faces',len(s.t),'published',out[key]['triangles'])
    return nodes
def nearest(g,case):
    return min(case.find_nearest(Vector(q0))[3] for q0 in g)
def run():
    nodes=rig()
    h=nodes['Handles'];g=nodes['Gloves'];c=nodes['Cockpit']
    H=h.tree();G=g.tree()
    grabs=H.overlap(G)
    print('Grip versus glove',len(grabs),flush=True)
    steps=[]
    width=ref.HANDLE_TRAVEL
    low=np.inf
    for j in range(21):
        dx=j*width/20.
        C=c.tree((dx,0.,0.))
        hits=H.overlap(C);w=G.overlap(C)
        row={'compression_cm':float(dx),'handle_case_pairs':len(hits),'glove_case_pairs':len(w)}
        if hits:
            ix,iy=np.asarray(hits).T
            x=h.p[ix];y=c.p[iy]
            row.update(handle_regions=bounds(x),case_regions=bounds(y),case_example=five(y[0]))
        if j in (0,5,10,15,20):
            still=nearest(h.v,C)
            row['nearest_handle_vertex_to_case_mm']=float(still*10.)
            low=min(low,still)
            pin=np.array([q0+(dx,0.,0.) for q0 in c.v if -139.<=q0[0]<-108. and 165.<=q0[2]<222.])
            row['nearest_case_vertex_to_handle_mm']=float(nearest(pin,H)*10.)
            low=min(low,row['nearest_case_vertex_to_handle_mm']/10.)
            print(row,flush=True)
        steps.append(row)
    # The pitch frame and the travelling barrel have no stationary links
    # which move with the hands. Explicitly test both recoil endpoints.
    clearance=[]
    for stroke in (0.,.5,1.):
        for offset in (0.,.5,1.):
            for key in ('Pitch','Slide'):
                x=offset*width-(stroke*ref.RECOIL if key=='Slide' else 0.)
                A=nodes[key].tree((x,0.,0.))
                clearance.append((key,stroke,offset,len(A.overlap(H)),len(A.overlap(G))))
    info=dict(grip_glove_pairs=len(grabs),press=steps,minimum_sampled_gap_mm=float(10*low),
        named_dynamic_pairs=clearance)
    save(LOG/'Suspension.json',info)
    print('Combined',sum(r['handle_case_pairs']+r['glove_case_pairs']for r in steps),sum(r[-2]+r[-1]for r in clearance),flush=True)
if __name__=='__main__':run()
