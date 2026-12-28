"""Read and summarize raw binary FBX channels without applying animation compression."""
from pathlib import Path
import sys, struct, zlib, json, math
ROOT=Path(__file__).resolve().parent
def read(path):
    f=path.open('rb');header=f.read(23);version=struct.unpack('<I',f.read(4))[0]
    assert header.startswith(b'Kaydara FBX Binary')
    layout='QQQB' if version>=7500 else 'IIIB'
    def take(spec):
        key='<'+spec
        return struct.unpack(key,f.read(struct.calcsize(key)))
    def property_value():
        tag=f.read(1).decode('ascii')
        if tag in 'YILFDC':return take(dict(Y='h',I='i',L='q',F='f',D='d',C='?')[tag])[0]
        if tag in 'SR':
            b=f.read(take('I')[0])
            return b.decode('utf-8',errors='replace').split('\0')[0] if tag=='S' else '<binary>'
        n,code,sz=take('III')
        b=f.read(sz)
        if n>10000:return '<geometry>'
        if code:b=zlib.decompress(b)
        return struct.unpack('<'+str(n)+dict(i='i',l='q',f='f',d='d',b='b',c='B')[tag],b)
    def node():
        end,num,amount,ln=take(layout)
        if not end:return None
        key=f.read(ln).decode('ascii',errors='replace');ps=[property_value() for _ in range(num)]
        subs=[]
        while f.tell()<end:
            item=node()
            if item is None:break
            subs.append(item)
        f.seek(end)
        return key,ps,subs
    objs={}
    while True:
        item=node()
        if item is None:break
        objs[item[0]]=item[2]
    f.close()
    return objs
def inspect(path):
    nodes=read(path)
    byid={r[1][0]:r for r in nodes['Objects']}
    children={}
    pairs=[p[1] for p in nodes['Connections']]
    for p in pairs:
        children.setdefault(p[2],[]).append((p[1],p[3] if len(p)>3 else None))
    result={}
    for obj,(kind,attr,subs) in byid.items():
        if kind!='Model' or attr[1] not in ('Armature','root','Jaw_L','Jaw_R','Flange','Bend','Roll','Elbow','Shoulder','Turntable'):continue
        name=attr[1];base={};local_curves={}
        for k,values,defs in subs:
            if k=='Properties70':
                for key,p,rest in defs:
                    if p[0].startswith('Lcl') or p[0] in ('RotationOrder','PreRotation','PostRotation','InheritType','RotationActive'):
                        base[p[0]]=p[4:]
        for cid,prop in children.get(obj,[]):
            if byid[cid][0]!='AnimationCurveNode':continue
            curves={}
            for cv,channel in children.get(cid,[]):
                data={k:ps[0] for k,ps,rest in byid[cv][2] if ps}
                samples=list(data.get('KeyValueFloat',[]))
                ticks=list(data.get('KeyTime',[]));assert len(samples)==len(ticks)
                curves[channel]=dict(count=len(samples),first=ticks[0]/46186158000*30,last=ticks[-1]/46186158000*30,range=[min(samples),max(samples)],samples=samples)
            local_curves[prop]=curves
        result[name]=dict(defaults=base,channels=local_curves)
    return result
if __name__=='__main__':
    path=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'AN_RBT_ARM_01_Service.fbx')
    result=inspect(path)
    out=ROOT/'QA'/(path.stem+'_channels.json')
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
    for n in ('Jaw_R','Jaw_L','Flange','Bend'):
        print(n,result[n]['defaults'])
        for typ,cs in result[n]['channels'].items():
            print(typ,[(k,v['count'],[round(x,6) for x in v['range']],round(v['samples'][52],7)) for k,v in cs.items()])
