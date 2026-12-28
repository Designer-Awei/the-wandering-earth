"""Play the five-round station from an ordinary seven-map campaign, keeping the
test keys, chapter travel and verification save isolated from the working copy."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Bastion'))
from expedition import revision,runqa,BASE,B,read,digest
def mixed(tag):
    """Leave the seat for the three shield relays. Reboard for the core."""
    from expedition import deploy as three
    root,b,e=three(tag)
    f=b/'UE/qa_campaign.py'
    old=f.read_text('utf-8-sig')
    assert old.count('RaidWave FleetScore OfflineCount')==1
    new=old.replace('RaidWave FleetScore OfflineCount','RaidWave FleetScore OfflineCount BastionCredited BastionVisits')
    compile(new,str(f),'exec')
    f.write_text(new,encoding='utf8')
    return root,b,e
def deploy(tag):
    root,b,e=BASE(tag)
    assert root.name==tag and tag.startswith('Battery')
    for k,h in read(root/'freeze.json')['scripts'].items():assert digest(root/k)==h
    f=b/'UE/qa_campaign.py'
    old=f.read_text('utf-8-sig')
    assert old.count('class Space(qa_starlane.Case):')==1 and old.count("        if self.o['AtReturn']:")==1
    assert old.count('RaidWave FleetScore OfflineCount')==1
    old=old.replace('RaidWave FleetScore OfflineCount','RaidWave FleetScore OfflineCount BastionCredited BastionVisits')
    new=old.replace('class Space(qa_starlane.Case):', """import qa_apogee
class Space(qa_apogee.Case):
    def enter(self):
        super().enter()
        self.cinema=True
""").replace("        if self.o['AtReturn']:", """        if self.o['AtReturn']:
            summary=self.space.report
            keys='FleetScore BastionCredited BastionSpent BastionCount BastionStrikes BastionFrigates BastionDrones BastionTroops BastionSystems BastionTotal VanguardSunk BastionVisits handles bore activations witness NodeHits CoreHits AuxHits'.split()
            gun=self.stats['station_battery']={k:summary[k]for k in keys}
            assert gun['BastionCount']==0 and gun['BastionSpent']==gun['BastionStrikes']==5
            assert gun['BastionCredited']==gun['BastionDrones']+gun['BastionSystems']
            assert gun['VanguardSunk']==2 and gun['handles']['presses']==[1,2,3,4,5]and gun['bore']['cm']>0
            assert gun['NodeHits']==3 and gun['CoreHits']==gun['AuxHits']==1
            assert [v['remaining']for v in gun['activations']]==[4,3,2,1,0]
            assert [v['type'] for v in gun['activations']]==[1,1,6,4,5]
            assert all(a['out']>=1 for a in gun['activations'])
            assert self.o['OfflineCount']==gun['FleetScore']
""")
    compile(new,str(f),'exec')
    f.write_text(new,encoding='utf8')
    return root,b,e
if __name__=='__main__':
    rev,token=sys.argv[1:3]
    src=B.parent/'PolarShift_R4' if '--live' in sys.argv else HERE/'Stage/PolarShift_R4'
    revision(rev,src)
    runqa.deploy=mixed if 'DirectCore' in token else deploy
    runqa.run(rev,token,30)
