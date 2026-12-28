"""Per-key and interpolated V2 contact checks on authored skinned triangles."""
from motion_a import *
from contact import ring,rail
import json,sys
src=dict(np.load(P/'QA/A_rest.npz'))
bp=posespec()
def evaluate(seq,z,rate=1,save=True):
    data=[];angles=[];prior=None
    for i,p in enumerate(seq):
        v=deform(p,src)*1000.
        item={'frame':round(1.+i/rate,5),'error':round(max(abs(k) for k in p.err.values())*1000.,3),'legs':{k:round(q*1e3,3) for k,q in p.err.items() if k.startswith('foot')},'min_z':round(v[:,2].min(),5),'bends':[round(p.info['wrist_bend_'+h],2)for h in 'lr']}
        if z=='ICE':
            measurements={'rim':ring(v,src['tri'])}
        else:measurements={n:rail(v,src['tri'],*d) for n,d in p.info.get('rails',{}).items()}
        item['contact']={k:[round(a,6),round(b,6)] for k,(a,b,dst) in measurements.items()}
        if prior is not None:
            for n in p.orient:
                parent=p.parents[n]
                def loc(r):return r.orient[parent].T@r.orient[n] if parent else r.orient[n]
                angle=math.degrees(math.acos(np.clip((np.trace(loc(p)@loc(prior).T)-1.)*.5,-1.,1.)))*rate
                angles.append((round(angle,3),n,1.+i/rate))
        data.append(item);prior=p
    def ext(n):return max((q[n],q['frame'])for q in data)
    def wr(i):return max((q['bends'][i],q['frame']) for q in data)
    labels=set(k for r in data for k in r['contact'])
    worst={k:min((q['contact'][k][0],q['frame'])for q in data if k in q['contact'])for k in labels}
    floor=min((q['min_z'],q['frame']) for q in data)
    gross=max((x for x in angles if not any(m in x[1]for m in digits)),default=None)
    print(z,len(data),'IK peak mm',ext('error'),'min Z',floor,'bend',wr(0),wr(1),'angle',max(angles),'gross',gross,'gaps',worst,flush=True)
    if save:(P/'QA'/(z+'_analytical.json')).write_text(json.dumps(dict(samples=len(data),worst=worst,floor=floor,peak_joint_angles=sorted(angles,reverse=True)[:45],checks=data),indent=1))
    return data
def buildseq(z,rate=1):
    if z in ('ICE','LFT','COR'):
        func={'ICE':ice,'LFT':lft,'COR':cor}[z]
        return [func(Pose(*bp),1+i/rate)for i in range(150*rate+1)]
    from fps import game_pose,LENGTH
    return [game_pose(z,Pose(*bp),1+i/rate)for i in range((LENGTH[z]-1)*rate+1)]
if __name__=='__main__':
    for arg in sys.argv[1:]:
        z=arg.split('+')[0];r=int(arg.split('+')[-1]) if '+' in arg else 1
        evaluate(buildseq(z,r),z,r)

