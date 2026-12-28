"""Seat-local calibration. All values in UE cm, with +X to the left of the seated passenger."""
from b4_numeric import *
from b4_live import *
def near(rows,stage,key=None,target=0.,interior=False,avoid=0):
    idx=[i for i,r in enumerate(rows)if r['RideStage']==stage and i>=avoid and (not interior or not r['LensIndex'])]
    return min(idx,key=lambda i:abs(float(rows[i][key])-target))if key else idx[0]
def board(key):
    a=Replay(key);rows=a.rows
    names='pelvis head neck_01 upperarm_l upperarm_r calf_l calf_r hand_l hand_r thumb_03_l thumb_03_r index_03_l index_03_r foot_l foot_r'.split()
    phases={'free':near(rows,2,'age',.12),'caught':near(rows,3),'rest':near(rows,3,'LockAge',2.8),'release':near(rows,6,'StandAge',1.61)}
    for tm in (2.765,13.88,23.26,33.72):phases[f'impulse_{tm}']=near(rows,4,'FlightTime',tm)
    result={}
    cv=lambda v:(v*SWAP*100.).round(4).tolist()
    for name,i in phases.items():
        r=rows[i];T,U,h=a.at(i)
        bones={n:cv(T[BONES.index(n)].astype(float))for n in names}
        cap=chair(r['SH07']['cap'],r['Gimbal']);camera=chair(r['cam'],r['Gimbal'])
        eye0=T[BONES.index('head')]+U[BONES.index('head')]@np.array([0.,-.107,.059])
        result[name]={'sample':i,'stage':r['RideStage'],'lens':r['LensIndex'],'tilt':round(r['Tilt'],5),
            'harness':round(r['Harness'],5),'bodyShape':h.astype(float).round(5).tolist(),'load':round(r['Load'],4),
            'air_time':round(r['FlightTime'],5),'joints_cm':bones,'cap_cm':cv(cap),'author_eye_cm':cv(eye0),
            'camera_cm':None if r['LensIndex']else cv(camera),'shoulder_joint_span_cm':round(float(np.linalg.norm(np.subtract(bones['upperarm_l'],bones['upperarm_r']))),4),
            'latches_cm':{g:cv(chair(r['SuitLatch'+g],r['Gimbal']))for g in ('L','R')}}
    all_seated=[(i,r)for i,r in enumerate(rows)if r['RideStage']in (2,3,4,5)]
    err_pr=[];pr=[]
    for i,r in all_seated:
        m=coord(r['SH07']['root'],r['Gimbal'])
        err_pr.append([float(np.linalg.norm(m[:3,3])*1.e3),float(np.max(abs(m[:3,:3]-D@ueR(0.,90.,0.)@D)))])
        if r['RideStage']==2:
            pr.append(abs(r['Harness']*2.-r['SH07']['drive'][2]))
    m=np.max(err_pr,axis=0)
    out={'source':key,'anchor':'Seat_07A, UE cm, unrotated axes +X left, +Y forward, +Z up',
        'seat_root_count':len(all_seated),'peak_root_displacement_mm':float(m[0]),'peak_root_rotation_matrix_element':float(m[1]),
        'peak_fastening_clock_error_s':float(np.max(pr)),'phases':result}
    save(REP/(key+'-anchors.json'),out)
    t=result['free'];print(key,t['camera_cm'],t['joints_cm']['pelvis'],t['shoulder_joint_span_cm'],m,np.max(pr))
if __name__=='__main__':
    for tag in sys.argv[1:]:board(tag)
