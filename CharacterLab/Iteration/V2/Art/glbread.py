from pathlib import Path
import sys,os,re,hashlib,struct,json
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
for sd in [ROOT.parents[1]/'Lib',ROOT.parents[1]/'Art'/'preplib',ROOT/'preplib']:
 if sd.exists():sys.path.insert(0,str(sd))
import numpy as np
import cv2 as cv
cv.setNumThreads(3)
def source(code):
 p=next((ROOT.parents[2]/'Found'/'OpenModels').glob({'A':'da7b5c','B':'e57bd1'}[code]+'*.glb'))
 return p
class Model:
 def __init__(self,code):
  self.code=code; p=source(code);full=p.read_bytes()
  k=struct.unpack_from('<I',full,12)[0]
  self.hash=hashlib.sha256(full).hexdigest()
  self.d=d=json.loads(full[20:20+k]);self.b=memoryview(full)[28+k:]
  self.mats=[m['name'] for m in d['materials']]
  self.joints=[d['nodes'][i].get('name','?') for i in d['skins'][0]['joints']]
 def view(self,i):
  s=self.d['bufferViews'][i];a=s.get('byteOffset',0)
  return self.b[a:a+s['byteLength']]
 def read(self,i):
  ac=self.d['accessors'][i];v=ac['bufferView'];bv=self.d['bufferViews'][v]
  t=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']]); n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[ac['type']]
  return np.ndarray(shape=(ac['count'],n),dtype=t,buffer=self.view(v),offset=ac.get('byteOffset',0),strides=(bv.get('byteStride',t.itemsize*n),t.itemsize))
 def image(self,i):
  im=cv.imdecode(np.frombuffer(self.view(self.d['images'][i]['bufferView']),np.uint8),cv.IMREAD_UNCHANGED)
  return cv.cvtColor(im,{2:cv.COLOR_GRAY2RGB,3:cv.COLOR_BGR2RGB,4:cv.COLOR_BGRA2RGBA}[im.shape[-1] if im.ndim==3 else 2])
 def prim(self,slot):
  for mesh in self.d['meshes']:
   for pr in mesh['primitives']:
    if self.mats[pr['material']]!=slot: continue
    m={k:self.read(v) for k,v in pr['attributes'].items()}
    mx=max([float(np.max(abs(m['TEXCOORD_0']-v))) for k,v in m.items() if k.startswith('TEXCOORD_')])
    if mx>1e-5:raise ValueError('UV mismatch at '+slot)
    m.update(indices=self.read(pr['indices']).reshape(-1,3),name=mesh['name'])
    yield m
if __name__=='__main__':
 for c in 'AB':
  src=Model(c)
  for i in range(8):
   x=src.image(i)
   print(c,i,x.shape,np.percentile(x,[0,10,50,90,100],axis=(0,1)).astype(int).tolist())
  for slot in src.mats:
   for pr in src.prim(slot):
    v=pr['POSITION'];uv=pr['TEXCOORD_0']*1024;print(c,slot,pr['name'],len(v))
    if 'JOINTS_0' not in pr:continue
    js=pr['JOINTS_0'][np.arange(len(v)),pr['WEIGHTS_0'].argmax(axis=1)]
    for j in sorted(set(js)):
     n=src.joints[j];sel=(js==j)
     if not re.search(r'hand|wrist|thumb|pinky|index|middle|ring|head|arm|elbow',n.lower()) or re.search(r'^R_|_r_|segment|twist',n): continue
     print(n,int(sel.sum()),'xyz',v[sel].mean(0).round(1),'uv',uv[sel].min(0).round().astype(int),uv[sel].max(0).round().astype(int))

