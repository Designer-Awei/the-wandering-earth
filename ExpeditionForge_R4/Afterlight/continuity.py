"""Check actual exposed frames and the distance to the nearest 3D surfaces."""
from batch import *
def shotlist(take):
    return [ROOT/'Negative'/take/s for s in REGIONS]
def check(take):
    records={}
    stats={}
    for root in shotlist(take):
        ids=range(*REGIONS[root.name])
        rows={r['index']:r for r in map(json.loads,(root/'metadata.jsonl').read_text(encoding='utf8').splitlines())}
        assert set(rows)==set(ids)
        assert all(framefile(root,j).is_file()for j in ids)
        lum=np.array([rows[j]['luma']for j in ids])
        step=np.abs(np.diff(lum))
        fast=[(ids[j],round(step[j],2))for j in np.argsort(step)[-6:][::-1]]
        print(root.name,len(ids),'frames, biggest brightness steps',fast)
        metrics={'luma':[float(min(lum)),float(max(lum))],'change':fast,'avg_cost':np.mean([r['time']for r in rows.values()])}
        for pct in (0,1,2):
            if 'nearby'not in rows[ids[0]]:break
            entries=[(r['nearby'][pct],j)for j,r in rows.items()]
            metrics['near_%d'%pct]=sorted(entries)[:4]
        if 'near_0'in metrics:print('nearest .01% / 1% / median',*[metrics['near_%d'%k][0]for k in range(3)])
        stats[root.name]=metrics
        records[root.name]=rows
    for stage,start,end in [('ice',210,223),('engine',521,530)]:
        new='engine'if stage=='ice'else'orbit'
        print('overlap',stage,new,[(i,int(records[stage][i]['luma']),int(records[new][i]['luma']))for i in range(start,end+1,2)])
    dump(ROOT/'Negative'/take/'audit.json',stats)
def proof(take,name,seq,cols=4,w=374):
    h=2*round(w*27/128)
    path=ROOT/'Review'/(name+'.jpg')
    page=Image.new('RGB',(cols*w,math.ceil(len(seq)/cols)*h))
    for k,item in enumerate(seq):
        if type(item)is tuple:shot,j=item
        else:
            j=int(item);shot='ice'if j<217 else'engine'if j<526 else'orbit'
        file=framefile(ROOT/'Negative'/take/shot,j)
        with Image.open(file)as im:
            page.paste(im.resize((w,h),Image.Resampling.LANCZOS),(w*(k%cols),h*(k//cols)))
    page.save(path,quality=93)
if __name__=='__main__':check(sys.argv[1])
