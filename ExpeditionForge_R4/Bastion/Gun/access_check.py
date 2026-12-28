"""Read-only checks for the board-side gate. Replays handoff curves against real local mesh data.
Offsets are measured at Sight, not at the pawn root. Values are in cm.
"""
from sweep import *
def gates(c):
    x,y,z=c.T
    side=(z>198.)&((y<682.)|(2.*x+y<2510.)|(z>1296.))
    return {'no_camera_gate':np.ones(len(c),bool),'simple':(x<918.)|(y<700.),
            'sided':side,'with_reverse':side|((z>730.)&(x<862.))}
def paths(tree,camera,p,w,r=60,dismount=None):
    runs=[]
    for b in range(0,len(camera),512):
        clocks=np.arange(0.,.85 if dismount is None else max(.85,dismount+.55),1./r)
        traces=worldloc(p,w,camera[b:b+512],clocks,dismount)
        runs.append(np.stack([hits(tr,pt)for tr,pt in zip(tree,traces)],0).any((0,2)))
    return np.concatenate(runs)
def summarize(q,bad):
    stats={}
    for name,mask in gates(q).items():
        t=bad&mask
        stats[name]={'accepted':int(sum(mask)),'intersections':int(sum(t))}
    return stats
def generate():
    report={'assumptions':{'mesh':'Bastion Foot, Yaw, Pitch, Slide, Cockpit, Handles, Cell1-3','radius_from_ladder_cm':988,
        'pilot_radius_cm':REACH,'input':'Sight world camera positions','frames':'60 Hz entry, additional quick exit',
        'poses':'3 starting wave elevations and headings, 0/1/2 spent, full rest recoil',
        'limits':'Mesh centreline only. No frustum, environment, near clip or external camera obstacles included.'},'waves':[]}
    rng=np.random.default_rng(143211)
    q=rng.uniform(-990.,990.,size=(160000,3))
    q=LADDER+q[np.linalg.norm(q,axis=1)<=988.]
    body=grid(18)
    offsets={'first':(3.,0.,70.4),'right':(-306.,61.,93.4),'left':(-306.,-61.,93.4),
             'lateral_port':(3.,-309.,93.4),'lateral_stbd':(3.,309.,93.4),'reverse':(309.,61.,93.4)}
    report['access']={k:{'fixed_eye_offset_cm':list(o),'admitted':{label:int(sum(a))for label,a in gates(body+o).items()}}
        for k,o in offsets.items()}
    for j,(p,w)in enumerate(((2.5,-19.44),(4.1,10.6),(-.97,-2.))):
        tree=scenes(j)
        flag=paths(tree,q,p,w)
        data=summarize(q,flag)
        print('Wave',j+1,len(q),data,flush=True)
        selected=q[gates(q)['with_reverse']]
        # Reuse the broad region for the early-exit control at 30 Hz.
        pick=rng.choice(len(selected),12000,replace=False)
        extra=selected[pick]
        variants={}
        for rate,leave,tested in [(30,.251,selected),(30,.35,selected),(60,.35,extra),(120,.35,extra)]:
            flash=paths(tree,tested,p,w,rate,leave)
            cy=gates(tested)['sided']
            variants[f'{rate}-{leave}']={'quick_exit_s':leave,'hz':rate,
                 'admitted_camera_count':int(sum(cy)),'hits':int(sum(cy&flash)),
                 'example_eye_positions':tested[cy&flash][:4].tolist(),
                 'with_reverse_admitted':len(tested),'with_reverse_hits':int(sum(flash))}
        print('Early exit',[(k,v['hits'])for k,v in variants.items()],flush=True)
        x,y,z=q[flag].T
        stats={'min_y_if_z_gt_198':float(y[z>198].min()),'min_2x_plus_y_if_z_gt_198':float((2*x+y)[z>198].min()),
             'max_z':float(z.max()),'min_x_if_z_gt_730':float(x[z>730].min())}
        report['waves'].append({'wave':j+1,'pose':[p,w],'accepted_paths':data,
             'exit_variants':variants,'measured_hit_bounds':stats})
        del tree
    save(LOG/'AccessGate.json',report)
if __name__=='__main__':generate()
