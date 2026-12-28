"""Inspect the live HUD field versus independently sampled hostile positions.
Only observe on screen. Does not inject aim, damage, map state or counter values."""
import qa_bastion,qa_bwing,qa_bwatch
from qa_bastion import *
Parent=qa_bwing.Case if ARG.lower().startswith('late') else qa_bwatch.Case if 'scout' in ARG.lower() else qa_bastion.Case
class Case(Parent):
    def enter(self):
        super().enter()
        self.sight=self.r.pc.get_hud()
        self.display=[];self.report['sight_samples']=self.display
        self.max_shown={1:0,2:0};self.ignored=0
    def record(self,n,t):
        super().record(n,t)
        v=lambda k:get(self.p,k);r=lambda k:get(self.node,k)
        if not GPU or not v('OnBastion') or v('BastionLeaving') or v('BastionAge')<.8:return
        wave=v('RaidWave')
        if wave not in (1,2) or not r('VanguardOpen') or r('VanguardWave')!=wave or r('BastionAirborne') or r('BastionClass')!=1 or r('BastionCount')==0:return
        loc=next(ship.get_actor_location() for ship in self.ships if get(ship,'Order')==wave)
        guards=[o for o in self.actors if get(o,'Squadron')==wave and get(o,'Targetable') and not get(o,'Dormant') and get(o,'Design')<4]
        inside=[get(o,'WingSlot') for o in guards if (o.get_actor_location()-loc).length()<plan.CONVOY_RADIUS]
        shown=get(self.sight,'EscortsInRange')
        self.display.append([n,wave,round(v('RaidAge'),4),shown,len(inside),sorted(inside)])
        self.max_shown[wave]=max(shown,self.max_shown[wave])
    def frame(self,n,t):
        end=super().frame(n,t)
        if not end:return end
        assert GPU
        rows=self.display;late=ARG.lower().startswith('late')
        stable=[j for j in range(2,len(rows))if rows[j][0]-rows[j-2][0]==2 and rows[j][4]==rows[j-1][4]==rows[j-2][4]]
        mismatches=[rows[j] for j in stable if rows[j][4]!=rows[j][3]]
        report=dict(complete=len(rows),stable=len(stable),bad=len(mismatches),first=mismatches[:5],peaks=self.max_shown)
        self.report['sight']=report
        checks=self.report['assertions']
        checks.update(live_count=len(stable)>40 and not mismatches,
                      four_in_first=self.max_shown[1]==4,
                      display_when_spread=any(s[2]>20. and s[3]==s[4]==0 for s in rows) if late else self.max_shown[2]==5)
        assert all(checks.values()),report
        return True
