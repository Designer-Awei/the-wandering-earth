"""One uninterrupted hold. The independent supplycanal case tests cancellation."""
import qa_showpower
from qa_showpower import *
class Case(qa_showpower.Case):
    def frame(self,n,t):
        result=super().frame(n,t)
        if GPU and 59.9<=t<=65.4 and not result:
            name='A%05d.png'%n
            path=self.out/name
            u.SystemLibrary.execute_console_command(self.r.world,'Shot -nosuffix filename="'+path.as_posix()+'"',self.r.pc)
        if result:
            times={row[0]:row[1]for row in self.r.doc['events']}
            if 'contact' in times and 'release'in times:
                hits=[e[0]for e in self.events if e[1:3]==('press','E') and times['contact']<=e[0]<times['release']]
                self.checks['first_hold']=len(hits)==1 and abs(times['release']-hits[0]-1.1*HZ)<2
        return result
