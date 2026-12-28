"""Preserve a continuous native take of the hand-off, using the campaign test controls."""
import qa_supply
from qa_supply import *
class Case(qa_supply.Case):
    def enter(self):
        super().enter()
        self.waitfor=None;self.images=self.r.doc['images']
    def select(self,n,keys):
        if get(self.p,'Driving') and get(self.p,'CanPark') and self.waitfor is None:
            self.waitfor=n
        if self.waitfor is not None and n-self.waitfor<HZ*1.00:
            keys={'SpaceBar':1.}
        if self.leaving and 'W'in keys:keys['LeftShift']=1.
        super().select(n,keys)
    def snap(self,n,tag):
        pass
    def frame(self,n,t):
        result=super().frame(n,t)
        if GPU and get(self.p,'TruckX')>9870. and not result:
            label='F%05d'%n
            path=self.out/(label+'.png')
            self.images.append(n)
            u.SystemLibrary.execute_console_command(self.r.world,'Shot -nosuffix filename="'+path.as_posix()+'"',self.r.pc)
        return result
