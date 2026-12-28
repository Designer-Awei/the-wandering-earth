"""Continuity sessions in one uninterrupted take, with no third party voice samples."""
from cast import *
from directing import save
from copy import deepcopy
def stage():
    z={}
    def take(k,a,b,temperature=.8):
        n=deepcopy(matrix['Door'])
        n.update(spoken=a,instruct=b,max_seconds=8.8,temperature=temperature)
        z[k]=n
    wording='内闸锁定，开始减压。外闸已解锁，请检查安全索。增压完成，可以开启内闸。'
    take('LockA',wording,matrix['Cabin']['instruct'],.71)
    take('LockB','内闸锁定。开始减压。外闸已解锁，请检查安全索。增压完成，可以开启内闸。','标准普通话。三十岁左右的女声，沉着，柔和，清楚，专业的太空舱广播。语调简单、平静，像安静的火车车厢里，同一位乘务员用相同的声音连贯地提醒乘客。',.773)
    take('LockC',wording,'普通话，清晰温和的女声，在安静的客舱提醒乘客，像在跟身边的旅客讲话，轻柔而专业。每句话之间留半秒钟。',.687)
    save('PAContinuous',z)
    z={}
    def urgent(k,t,actor,temp):
        n=deepcopy(matrix['Attack'])
        n.update(synthetic_actor='VD/'+actor+'.wav',spoken=t,max_seconds=4.15,temperature=temp)
        z[k]=n
    urgent('AlertA','不好！基站遇袭！跟紧笨笨，去抢回电梯！','D01',.91)
    urgent('AlertB','基站遇袭了！跟紧笨笨。去抢回电梯！','D05',.87)
    urgent('AlertC','基站遇袭！跟紧笨笨，去抢回电梯！','D06',.9)
    urgent('AlertD','基站遇袭！基站遇袭！跟紧笨笨，去抢回电梯！','D01',.864)
    urgent('AlertE','基站遇袭！跟紧笨笨，去抢回电梯！','D05',.862)
    urgent('AlertF','等等！基站被袭击了！跟紧笨笨，去抢回电梯！','D01',.933)
    save('AlertPass',z)
if __name__=='__main__':stage()
