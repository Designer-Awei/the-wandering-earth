"""Read-only analysis of sparse UE D3D12 stills from the stock and integrated projects.
No resampling, exports, synthesized pixels, emulation of clouds or retiming.
A fixed centre region keeps corner overlays and the bottom supplier strip out.
"""
from run_lift import *
import numpy as np
from PIL import Image
import scipy.ndimage as nd
from statistics import median
def rounded(num):return round(float(num),4)
def kernel(ar):
    return nd.gaussian_filter(ar,1.5,mode='reflect',truncate=3.333)
def metrics(a,b):
    l=np.array([.2126,.7152,.0722],dtype='float32')
    a=(a*l).sum(axis=2);b=(b*l).sum(axis=2)
    u,v=kernel(a),kernel(b)
    u2,v2=u**2,v**2
    uv=u*v
    # local 11x11 SSIM of display-coded luminance
    c1,c2=(255*.01)**2,(255*.03)**2
    lin=(2*uv+c1)/(u2+v2+c1)
    ss=lin*((2*(kernel(a*b)-uv)+c2)/(kernel(a*a)-u2+kernel(b*b)-v2+c2))
    def light(x):
        return dict(mean=rounded(x.mean()),sd=rounded(x.std()),p95=rounded(np.percentile(x,95)),dark=rounded((x<4.).mean()),bright=rounded((x>251.).mean()))
    return dict(ssim=rounded(ss[5:-5,5:-5].mean()),mae=rounded(np.abs(a-b).mean()),delta=rounded((b-a).mean()),old=light(a),installed=light(b))
def take(name,p):
    file=PROOF/'Views'/name/(p+'.png')
    with Image.open(file)as raw:
        x,y=raw.size
        roi=np.asarray(raw)[int(y*.165):int(y*.821),int(x*.045):int(x*.955),:3]
        return roi.astype('float32')
def compare(left,right):
    get=lambda n:read(PROOF/(n+'.json'))
    a,b=get(left),get(right)
    sr,gr=get(left+'_frames'),get(right+'_frames')
    def event(record,images):
        return {key:record[t]for key,t in images.items()}
    aa,bb=event(sr,a['images']),event(gr,b['images'])
    metrics0={}
    for k,x in aa.items():
        if k not in bb:continue
        y=bb[k]
        if x[3]!=y[3]or x[10]!=y[10]or abs(x[8]-y[8])>.001:continue
        a0,b0=take(left,k),take(right,k)
        if a0.shape!=b0.shape:continue
        metrics0[k]=dict(flight=x[8],stage=x[3],lens=x[10],
            cameraMaxCM=rounded(max(abs(i-j)for i,j in zip(x[18],y[18]))),
            cameraMaxDeg=rounded(max(abs((i-j+180.)%360.-180.)for i,j in zip(x[19],y[19]))),
            **metrics(a0,b0))
    data=dict(stock=left,replay=right,region='[4.5%,95.5%) width by [16.5%,82.1%) height. No image scaling, 8-bit luma.',
              size=a['window'],ordered=list(metrics0),frames=metrics0)
    for key,pred in [('flight',lambda v:v['stage']==4),('cabin',lambda v:v['stage']==4 and v['lens']==0),('exterior',lambda v:v['stage']==4 and v['lens']>0)]:
        values=[v for v in metrics0.values() if pred(v)]
        if not values:continue
        data[key]=dict(samples=len(values),ssimMedian=rounded(median(v['ssim']for v in values)),
            ssimMin=min(v['ssim']for v in values),absMeanDeltaMax=max(abs(v['delta'])for v in values),
            maeMedian=rounded(median(v['mae']for v in values)),cmMax=max(v['cameraMaxCM']for v in values),degMax=max(v['cameraMaxDeg']for v in values),
            lightRange=[min(v['installed']['mean']for v in values),max(v['installed']['mean']for v in values)])
    path=PROOF/('Optical_'+right+'.json')
    write(path,data)
    print(left,right,len(metrics0),data.get('flight'),flush=True)
    print('weakest same-time views',sorted((v['ssim'],k,v['delta'])for k,v in metrics0.items() if v['stage']==4)[:4],flush=True)
if __name__=='__main__':
    for arg in sys.argv[2:]:compare(sys.argv[1],arg)
