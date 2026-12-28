"""Seven-map controller replay plus battery readbacks, without changing the B4 driver.
Only adds observations on frames already scheduled for getall or a still.
"""
from prove_game import *
import desktop_check
class Voyage(Run):
    def compositions(self,groups):
        images=super().compositions(groups)
        shots=self.meta['maps'][3]['station_battery']['activations']
        for i,a in enumerate(shots):
            for moment,suffix in ((a['fired']-round(.14*self.hz),'Charged'),(a['arrived']+round(.72*self.hz),'Burst')):
                assert moment not in images['Orbit']
                images['Orbit'][moment]='B0'+str(i+1)+'_'+suffix
        return images
    def material(self,cmds,world,index,frame):
        rows,key=super().material(cmds,world,index,frame)
        if world=='Orbit'and frame in self.readback and 0<=index<self.decks['Orbit'][1]-2:
            rows=rows[:2]+monitor(HERO,*SUIT,'AtReturn','Rescued','Reentered','Downed','FleetOver','FleetScore','OfflineCount','ShieldLoss','RaidWave','Life','Checkpoint','TestVisit')+monitor(GUN,*POWER)+monitor(RELAY,*EXTRA)+rows[2:]
        return rows,key
    def play(self):
        super().play()
        # Use the standalone test's original criteria, scoped to chapter 4.
        saved=self.frames
        try:
            self.frames=collections.OrderedDict((k,v) for k,v in saved.items()if v.get('map')=='Orbit')
            self.station_pass=Battery.score(self)
        finally:self.frames=saved
        assert self.station_pass
if __name__=='__main__':
    desktop_check.Run=Voyage
    desktop_check.main()
