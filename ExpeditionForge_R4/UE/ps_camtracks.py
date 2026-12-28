"""Embed the director's sampled cameras in editable runtime assets."""
from bodycams import *
import csv
def allkeys():
    for clip in ('Unload','Ignition'):
        p=B/'RigLab'/clip/'Framing.csv'
        with p.open(encoding='utf-8-sig',newline='') as f:
            data=[tuple(float(row[n]) for n in ['Time_s','World_X','World_Y','World_Z','Pitch','Yaw','Roll','HFOV'])+(53.,6.3)for row in csv.DictReader(f)]
        yield clip,data
    calls=read(B/'CineLab/Editorial/Runtime/AlignedCall.json')
    for sh in calls+[sh for sh in read(B/'CineLab/Frames/CameraFrames.json')if sh['program'] not in ('Call','Title')]:
        data=[]
        for i,row in enumerate(sh['points']):
            r,p,y=row['rot']
            if i:
                while y-data[-1][5]>180:y-=360.
                while y-data[-1][5]<-180:y+=360.
            data.append((i/(sh['frames']-1),*row['pos'],p,y,r,row['fov'],row['focus'],row['aperture']))
        yield sh['code'],data
def run():
    ret={}
    def channel(rows,k):
        ch=u.RichCurve()
        seq=[props(u.RichCurveKey(),time=row[0],value=row[k],interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)for row in rows]
        ch.set_keys(seq)
        return ch
    for clip,rows in allkeys():
        for n,k in [('Head',1),('Rotation',4),('Lens',7)]:
            cr=new(asset(clip,n),u.CurveVector,u.CurveVectorFactory())
            if ARG!='verify':
                props(cr,float_curves=[channel(rows,k+j)for j in range(3)])
                save(cr)
            err=max(max(abs(ta-tb)for ta,tb in zip(xyz(cr.get_vector_value(row[0])),row[k:k+3]))for row in rows)
            assert err<(.00051 if n=='Rotation' else .53),(clip,n,err)
            ret[clip+n]=[len(rows),err]
    return ret

