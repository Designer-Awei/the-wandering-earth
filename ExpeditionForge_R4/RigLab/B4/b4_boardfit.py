"""Re-fit a single left-boot step to clear the footrest even when entering at the closest walkable position."""
from pathlib import Path
from b4_numeric import *
import b4_motion as origin
from b4_observe import sample
from b4_fit import getfield
from b4_live import *
from b4_observe import Trace
import b4_observe as observed
DST=Q/'Corrections/Boot'
def variant(peak=10.,on=.251,middle=.354,off=.513):
    code=(Q/'Corrections/Before/b4_motion.py').read_text('utf8')
    needle='        foot_to(p,n,foot,toe_pitch,ctx)'
    assert code.count(needle)==1
    addition=f"""        # Lift the leading sole before the entrance-side footrest corner. No change to the supporting boot.
        if n=='l':foot[2]+={peak:.5f}*m.bump(t,{on:.5f},{middle:.5f},{off:.5f})
"""
    return code.replace(needle,addition+needle)
def candidate(peak,*args):
    code=variant(peak,*args);folder=DST;folder.mkdir(parents=True,exist_ok=True)
    namespace={'__file__':str(folder/'b4_motion.py'),'__name__':'board_stage'}
    exec(compile(code,str(folder/'b4_motion.py'),'exec'),namespace)
    series=namespace['series']('Board')
    T=np.array([[a.pos[b]for b in BONES]for a in series]);U=np.array([[a.orient[b]for b in BONES]for a in series])
    np.savez(folder/'Board.npz',U=U,T=T)
    (folder/'b4_motion.py').write_text(code,encoding='utf8')
    original=np.load(Q/'Corrections/Before/Actions/Board.npz')
    changed=np.maximum(np.max(abs(T-original['T']),axis=(0,2)),np.max(abs(U-original['U']),axis=(0,2,3)))>1.e-9
    assert set(np.asarray(BONES)[changed]).issubset({'thigh_l','calf_l','foot_l','ball_l','knee_pt_l','foot_ik_l','thigh_twist_01_l','calf_twist_01_l'})
    return [BONES[i]for i in np.flatnonzero(changed)]
class Test:
    def __init__(self,key):
        self.live=Replay(key);self.key=key
        self.ix=[i for i,r in enumerate(self.live.rows)if r['RideStage']==1 and .195<r['Settling']<.574]
        self.fr=np.array([self.live.rows[i]['SH07']['drive'][1]*30 for i in self.ix])
        self.r=[]
        for i in self.ix:
            m=coord(self.live.rows[i]['SH07']['root'],self.live.rows[i]['Gimbal']);m[:3,:3]=m[:3,:3]@D@BASIS
            self.r.append(m)
        self.r=np.asarray(self.r)
    def replay(self):
        backup=observed.SRC
        observed.SRC=DST
        try:T,U=sample('Board',self.fr)
        finally:observed.SRC=backup
        T=np.einsum('nij,nkj->nki',self.r[:,:3,:3],T)+self.r[:,None,:3,3];U=self.r[:,None,:3,:3]@U
        for j,i in enumerate(self.ix):yield i,(T[j],U[j],np.asarray(self.live.rows[i]['SH07']['bodyShape']))
    def scan(self,s,f):
        results=[]
        for i,p in self.replay():
            v=s.animate(p);r=self.live.rows[i]
            d=f.query(v,location('Pedestal',r))*1000.
            j=d.argmin();results.append([round(float(d[j]),3),i,round(float(r['Settling']),5),cmworld(v[j])])
        return min(results)
def run():
    s=Project(parts=tuple(GROUPS[:2]),zones=('boot_l',),pitch=.007);F=getfield('Pedestal')
    tests=[Test(key)for key in ('Team_Main30','Team_Main60','pose60')]
    for peak in (0.,6.,8.,10.,12.,14.,16.):
        names=candidate(peak)
        print(peak,names,[t.scan(s,F)for t in tests],flush=True)
if __name__=='__main__':run()
