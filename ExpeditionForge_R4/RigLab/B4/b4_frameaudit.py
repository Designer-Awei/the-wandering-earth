"""Offline post-tick checks. Never opens the editor. Requires b4_measure or b4_sensors traces."""
from b4_numeric import *
from b4_live import *
def stats(a):
    return np.round(np.percentile(a,[0,50,95,100]),6).tolist() if len(a) else []
def simple(key):
    reel=Replay(key);rows=reel.rows
    # Measurements are in cm inside UE. The hardware moves with the original gimbal; this is a relative rotation test.
    yaw=[];latched=[];bylens={};nstage=[];peak_hold=0.;partial=0.;h0=0.;rewind=False
    shown=[];arm=[];camview=[];fov=[]
    ids=[];refs=read(B/'Data/FlightSockets.json')
    for i,r in enumerate(rows):
        s=r['RideStage'];a=r['SH07'];c=r['LensIndex']
        bylens[c]=bylens.get(c,0)+1
        if not nstage or nstage[-1]!=s:nstage.append(s)
        if r['InSeat'] and a['blend'][3]<=.000001 and not (r['SuitLatchL'][-1] or r['SuitLatchR'][-1]):
            ids.append(i)
            for n in ('SuitLatchL','SuitLatchR'):
                v=location(n,r)[:3,:3]
                deg=float(np.rad2deg(np.linalg.norm(v-np.eye(3))/np.sqrt(2.)))
                if deg>.001:deg=float(np.degrees(np.arccos(np.clip((np.trace(v)-1.)*.5,-1.,1.))))
                yaw.append(deg)
                if abs(deg)>.001:latched.append([i,n,round(deg,6)])
        if s==2:
            p=r['Harness']
            if p<h0-.0001:
                partial=max(partial,h0);rewind=True
            h0=p;peak_hold=max(peak_hold,p)
        if not c:
            fov.append(r['cam'][6])
        if 'body' in a:
            # Confirm both rigid pieces really follow the socket used by the SH character.
            b=np.asarray(a['body'])
            for n,v in [('Crown','cap'),('Yoke','armor')]:
                bind=refs[n];j=BONES.index(bind['socket'])
                root=ueTR(a['root'])
                tip=root[:3,:3]@(b[j,:3]*SWAP*.01+D@qmat(b[j,3:])@(np.array(bind['at'])*.01))+root[:3,3]
                pos=float(np.linalg.norm(tip-ueTR(a[v])[:3,3]))*1000.
                target=ueR(*a['root'][3:6])@qmat(b[j,3:])@ueR(*bind['rot'])
                delta=float(np.degrees(np.arccos(np.clip((np.trace(target.T@ueR(*a[v][3:6]))-1.)*.5,-1.,1.))))
                (arm if v=='armor'else shown).append([i,pos,delta])
        if s==4 and c==2 and 26.5<=r['FlightTime']<=31.:
            camera=r['cam'];w=(np.asarray(a['cap'][:3])-np.asarray(camera[:3]))@ueR(*camera[3:6])
            ab=w[1:]/max(w[0],1.e-5)/np.tan(np.deg2rad(camera[6]*.5))*np.array([1.,16./9.])
            camview.append([int(i),round(float(r['FlightTime']),5),round(float(np.linalg.norm(w)),4),ab.round(4).tolist()])
    out={'name':key,'frames':len(rows),'status':reel.info['issues'],'stages':nstage,'lenses':bylens,'full_poses':int(reel.recorded.sum()),
        'inside_fov_deg':stats(fov),'step_s':stats(np.diff([r['t']for r in rows])),'interior_recorded':sum(1 for r in rows if r['LensIndex']==0 and 'body'in r['SH07']),
        'fasten':{'partial_rewind':rewind,'partial_release_at':round(float(partial),6),'top_before_lock':round(float(peak_hold),6)},
        'latch':{'checked_pose_count':len(ids),'max_residual_deg':round(max(yaw),7)if yaw else None,'drift_probes':len(latched),'first':latched[:2]},
        'station2':{'samples':len(camview),'nearest_helmet_cm':min(camview,key=lambda x:x[2])if camview else None},
        'gear':{n:{'mm':stats(np.array(a)[:,1]),'deg':stats(np.array(a)[:,2]),'worst':max(a,key=lambda t:t[1])}
            for n,a in [('Crown',shown),('Yoke',arm)]if a}}
    save(REP/(key+'-frameaudit.json'),out)
    print(key,out['frames'],out['lenses'],out['latch'],out['station2'],out['gear'])
if __name__=='__main__':
    for k in sys.argv[1:]:simple(k)
