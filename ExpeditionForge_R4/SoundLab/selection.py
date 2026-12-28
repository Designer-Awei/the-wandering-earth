"""Final voice print decisions. Each change is traceable to a take, sample range and role."""
from cast import D,matrix
from pathlib import Path
import json
def initial():
    jobs={k:dict(source='01/'+k,exclude=[],start=.042,end=None,level=0,pace=1.,trim=[],
                 pitch=1.,text=m['text'])for k,m in matrix.items()}
    def choose(k,src=None,**kwargs):
        if src:jobs[k]['source']=src
        jobs[k].update(**kwargs)
    choose('Sun','01/Sun',exclude=[(1.63,1.965),(2.235,2.381),(3.716,3.881)],pace=1.026)
    choose('Home',None,pitch=.987)
    choose('Radio','02/RadioA',pitch=.936)
    choose('Carry',None,pitch=.958,exclude=[(1.755,1.966)])
    choose('Unload','02/UnloadA',pitch=.981)
    choose('Attack','02/AttackB',start=.271,exclude=[(.556,.768),(1.704,1.886)],pitch=.949)
    choose('Burn',None,exclude=[(1.377,1.516)],pace=1.049)
    choose('Distress','02/DistressE',exclude=[(.551,.682),(1.178,1.306),(2.644,2.78)],pitch=.984)
    choose('Bridge','01/BridgeA',text='桥……桥断了！我在对面的维护舱！')
    choose('Passenger','02/PassengerA',pitch=.98)
    choose('HeavyOpen',None,pitch=.96)
    choose('Heavy',None,pitch=.93)
    choose('BaseAlert',None,exclude=[(2.438,2.739)])
    choose('Door',None,exclude=[(.975,1.367)])
    choose('Homeway',None,exclude=[(.787,1.104)])
    choose('WaveOne',None,exclude=[(1.47,1.675)])
    choose('LockAlert',None,exclude=[(1.20,1.473)])
    return jobs
def current():
    jobs=initial()
    p=D/'Notes/Selection.json'
    if p.exists():
        for k,row in json.loads(p.read_text('utf8')).items():
            jobs[k]=dict(initial()[k],source=row['source'],start=.035,end=None,exclude=[],pace=1.,pitch=1.,text=matrix[k]['text'])
            jobs[k].update(**row)
    return jobs
