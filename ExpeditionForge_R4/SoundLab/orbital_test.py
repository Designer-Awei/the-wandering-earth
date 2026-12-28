from proof import *
patterns=['SSSS','SSSxxM','HHHHHHB','xTxTxK']
for two in [False,True]:
 for pat in patterns:
  levels=[];lu=[]
  for v in range(6):
   y=sum(burst(two,True,len(pat),pat,seed=1001*v+21))
   levels.append(round(float(db(truepeak(y))),2));lu.append(round(loudness(y),1))
  print(two,pat,max(levels),min(lu))
  assert max(levels)<-.8
m=Bus(8.4)
for pos,pattern in [(0.15,'SSS'),(1.38,'xxM'),(3.1,'SSS'),(4.55,'HHHHHHB')]:
 y=sum(burst(False,True,len(pattern),pattern))
 print(pattern,round(float(db(peak(y))),2));m.mix(y,pos)
m.mix(sound('FightBed')[:N(8.5)],0,db(.131))
out=fade(m.y*.74,.002,.15)
safe_write(D/'Tests/Orbital.wav',out)
print('finished',db(truepeak(out)))
