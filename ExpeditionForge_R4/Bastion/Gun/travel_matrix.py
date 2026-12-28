"""Cross-check the moving parts under simultaneous recoil, gimbal and cell travel."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from phase_check import *
pin(1)
def triangle_mesh(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def run():
    q={s:Shape(s) for s in ('Foot','Yaw','Slide','Cell','Pitch','Cockpit','Gloves','Handles')}
    moving={}
    for off in (0.,.25,.5,.75,1.):
        moving['Slide',off]=q['Slide'].tree((-ref.RECOIL*off,0.,0.))
        for j,pos in enumerate(ref.CELLS,1):
            moving['Cell'+str(j),off]=q['Cell'].tree(np.array(pos)+off*np.array(ref.CELL_TRAVEL))
    fixed={s:q[s].tree()for s in ('Pitch','Cockpit','Gloves')}
    report={'step_recoil_cm':ref.RECOIL*.25,'step_cell_cm':-ref.CELL_TRAVEL[0]*.25,
        'pitch_degrees':list(range(-24,25,4)),'yaw_degrees':list(range(-55,56,11)),
        'moving_mesh_tests':0,'moving_against_yaw':0,'moving_against_foot':0,'incidents':[]}
    for name,a in moving.items():
        for key,b in fixed.items():
            hp=a.overlap(b)
            if hp:report['incidents'].append({'moving':name,'other':key,'pairs':len(hp)})
            report['moving_mesh_tests']+=1
    for name in ('Handles','Gloves'):
        for t in (0.,.25,.5,.75,1.):
            if t==0. and name=='Gloves':continue
            moving[name,t]=q[name].tree((-ref.HANDLE_TRAVEL*t,0.,0.))
    for ang in report['pitch_degrees']:
        p=np.deg2rad(ang);c,s=np.cos(p),np.sin(p)
        r=np.array([[c,0.,-s],[0.,1.,0.],[s,0.,c]])
        y=q['Yaw']
        yaw=triangle_mesh((y.v-ref.PITCH)@r,y.t)
        for key,t in moving.items():
            hp=t.overlap(yaw);report['moving_against_yaw']+=1
            if hp:report['incidents'].append({'moving':key,'other':'Yaw','pitch':ang,'pairs':len(hp)})
        for turn in report['yaw_degrees']:
            j=np.deg2rad(turn);c2,s2=np.cos(j),np.sin(j)
            g=np.array([[c2,-s2,0.],[s2,c2,0.],[0.,0.,1.]])
            f=q['Foot']
            foot=triangle_mesh((f.v-ref.PIVOT)@g@r,f.t)
            for key,t in list(moving.items())+list(fixed.items()):
                hp=t.overlap(foot);report['moving_against_foot']+=1
                if hp:report['incidents'].append({'moving':key,'other':'Foot','pitch':ang,'yaw':turn,'pairs':len(hp)})
    print({k:v for k,v in report.items() if k!='incidents'},flush=True)
    print('Incidents',len(report['incidents']),report['incidents'][:4],flush=True)
    save(LOG/'TravelMatrix.json',report)
run()
