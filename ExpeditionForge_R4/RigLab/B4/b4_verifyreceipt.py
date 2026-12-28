"""Read-only validation of every manifest digest and relative evidence link. No engine process is involved."""
import re
from b4_receipt import *
def walk(d):
    if isinstance(d,list):
        for n in d:yield from walk(n)
    elif isinstance(d,dict):
        if {'file','sha256','bytes'}<=d.keys():
            yield d
        else:
            for v in d.values():yield from walk(v)
def run():
    x=read(REP/'PassengerEvidence.json');files=list(walk(x));assert len(files)>=75
    for item in files:
        f=W/item['file']
        assert f.resolve().is_relative_to(W.resolve())
        assert f.is_file() and f.stat().st_size==item['bytes'] and sha(f)==item['sha256'],item['file']
    refs=[]
    for p in (Q/'Passenger.zh.md',Q/'PassengerEvidence.zh.md'):
        for s in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
            f=(Q/s).resolve()
            assert f.is_relative_to(W.resolve()) and f.exists(),s
            refs.append(s)
    for k,d in read(Q/'Corrections/Applied.json').items():
        assert sha(Q/k)==d['staged'] and sha(Q/'Corrections/Before'/k)==d['before']
    print('Verified',len(files),'digests',len(refs),'links',len(x['views']),'views')
    for t in x['captures']:
        print(t['sample'],t['count'],[(k,z['poses'],z['pairs'])for k,z in t['validation'].items()])
if __name__=='__main__':run()
