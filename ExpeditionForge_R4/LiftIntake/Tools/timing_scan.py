from ue_trace import *
def pre(record,doc):
    p=session(record)/doc
    src=p/'Spans.csv';cache=p/'LongEvents.json'
    if not cache.is_file()or cache.stat().st_mtime<src.stat().st_mtime:
        spans=[]
        with src.open('rb',buffering=2**22)as f:
            next(f)
            for line in f:
                rest,t0,t1,dt,dep=line.rsplit(b',',4)
                dt=float(dt)
                if dt<.00044:continue
                _,th,_,ty=rest.split(b',',3)
                spans.append([th.decode('utf-8','replace'),ty.decode('utf-8','replace'),float(t0),float(t1),int(dep),round(dt*1000,3)])
        cache.write_text(json.dumps(spans,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    else:spans=read(cache)
    return spans
def details(name,doc='RHI',low='113',high='118',threshold='30',pattern='.*'):
    spans=pre(name,doc)
    print('records',len(spans))
    for th,ty,a,b,z,ms in spans:
        if not (a<float(high)and b>float(low)and re.search(pattern,th) and ms>float(threshold)):continue
        print('%7.4f %8.4f %7.2f %17.17s %2d %s'%(a,b,ms,th,z,ty[:90]))
if __name__=='__main__':details(*sys.argv[1:])

