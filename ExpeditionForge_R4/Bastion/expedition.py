"""Exercise the new battery by playing all seven maps with normal input.
This extends the B4 QA driver only in a private copy, keeping the original
B4 baseline, drive, lift, rescue, return and ending checks intact.
"""
from prove_game import *
import runqa
BASE=runqa.deploy
def revision(tag,project):
    snapshot_from(tag,project)
    d=key(tag)
    h=read(d/'freeze.json')
    if h.get('scripts'):
        assert all(digest(d/k)==v for k,v in h['scripts'].items())
        return
    for sub in ('Checks','Logs','Data','Drivers','Proof'):
        (d/B.name/sub).mkdir(parents=True,exist_ok=True)
    for src in [B/'host.py',B/'roads.py',*sorted((B/'UE').glob('*.py')),*sorted((B/'Art').glob('*.py'))]:
        k=(B.name+'/'+src.relative_to(B).as_posix())
        dst=d/k;assert dst==dst.resolve() and dst.is_relative_to(d)
        if not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dst)
        assert digest(src)==digest(dst)
        h.setdefault('scripts',{})[k]=digest(dst)
    save(d/'freeze.json',h)
def deploy(tag):
    d,b,e=BASE(tag)
    assert d.parent==ROOT and str(d.name).startswith('Battery')
    for k,h in read(d/'freeze.json')['scripts'].items():assert digest(d/k)==h
    f=b/'UE/qa_campaign.py'
    t=f.read_text('utf-8-sig')
    t=t.replace('class Space(qa_starlane.Case):',"""import qa_bastion
class Space(qa_bastion.Case):
    def enter(self):
        super().enter()
        self.core='DirectCore' in TAG
""")
    t=t.replace("        if self.o['AtReturn']:", """        if self.o['AtReturn']:
            summary=self.space.report
            gun={k:summary[k] for k in ('FleetScore','BastionCredited','BastionSpent','BastionCount','BastionStrikes','BastionFrigates','BastionDrones','BastionTroops','BastionSystems','BastionTotal','VanguardSunk','BastionVisits','handles','bore','activations')}
            self.stats['station_battery']=gun
            assert gun['BastionSpent']==gun['BastionStrikes']==3 and gun['BastionCount']==2,gun
            assert gun['BastionCredited']==gun['BastionDrones']+gun['BastionSystems'] and self.o['OfflineCount']==gun['FleetScore'],gun
            assert gun['VanguardSunk']==2 and gun['handles']['presses']==[1,2,3]and gun['bore']['cm']>0,gun
            assert [s['wave'] for s in gun['activations']]==[1,2,3]and (gun['BastionSystems']==3 or gun['activations'][-1]['exposed']==3),gun""")
    assert 'station_battery'in t and 'class Space(qa_bastion.Case)'in t
    compile(t,str(f),'exec');f.write_text(t,encoding='utf-8')
    return d,b,e
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('rev');ap.add_argument('token')
    ap.add_argument('--hz',type=int,default=30,choices=(30,60))
    ap.add_argument('--live',action='store_true')
    args=ap.parse_args()
    revision(args.rev,(B.parent if args.live else B/'Bastion/Stage')/'PolarShift_R4')
    runqa.deploy=deploy
    runqa.run(args.rev,args.token,args.hz)
