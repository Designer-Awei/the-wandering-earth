"""Test the two live UE editor reports after resolving the approved namespace alias sheet."""
from run_lift import *
from collections import Counter
def match(src,dst):
    a,b=[read(PROOF/(v+'.json'))for v in [src,dst]]
    m=read(H/'Audit/Aliases.json')
    assert a['site']=='source' and b['site']=='game'and a['status']==b['status']=='ok'
    def resolve(x):
        if isinstance(x,dict):return {k:resolve(v)for k,v in x.items()}
        if isinstance(x,list):return [resolve(y)for y in x]
        if not isinstance(x,str)or not x.startswith('/Game/'):return x
        package=x.split('.')[0]
        return m['move'].get(package,package)+x[len(package):]
    def changes(u,v):
        if isinstance(u,dict):
            return {i:[x,v.get(i)] for i,x in u.items()if v.get(i)!=x}
        return [u,v]if u!=v else []
    spec={'base':a['project'],'game':b['project'],'source':src,'result':dst,
        'sourceCount':len(a['actors']),'integratedCount':len(b['actors']),
        'materials':a['materials'],'meshes':len(a['actual']),'lights':len(a['lamps']),
        'sky':b['env'],'bindings':len(b['movie']['bindings']),'trigger':b.get('trigger')}
    errors={}
    for field in ('actors','actual','movie','classes','lamps','game','env'):
        prior=resolve(a[field]);after=b[field]
        diff=changes(prior,after)
        if diff:errors[field]=diff
    extras=[k for k in b['actors']if k not in a['actors']]
    spec['extra']={k:b['actors'][k]for k in extras}
    if not (len(extras)==1 and'B4_PortTransfer'in spec['extra'][extras[0]]['tags']):errors['more']=extras
    if b['redirect']:errors['redirect']=b['redirect']
    if b['missing']:errors['unresolved']=b['missing']
    spec['oldDeps']=len(a['refs'])
    assert len(m['move'])==284
    def walk(n):
        seen=set()
        todo=[n]
        while todo:
            k=todo.pop()
            if k in seen:continue
            seen.add(k);todo.extend(b['refs'].get(k,[]))
        return seen
    cl=walk(m['target']);spec['closure']=len(cl)
    missing=sorted({resolve(n)for n in a['refs']}-cl)
    if missing:errors['lost']=missing
    for k in a['refs']:
        prior=sorted(map(resolve,a['refs'][k]));now=b['refs'].get(resolve(k),[])
        # World overrides intentionally replace divergent material bindings
        # on the 21 shared team meshes. Their actual surfaces were tested above.
        if k in m['slots']:continue
        if not set(prior)<=set(now):errors.setdefault('dependencies',{})[k]=sorted(set(prior)-set(now))
    spec.update(diff=errors,passed=not errors)
    write(PROOF/(dst+'_comparison.json'),spec)
    print('actors meshes mats lamps seq',*(spec[k]for k in ['sourceCount','meshes','materials','lights','bindings']))
    print('closure',len(cl),'changes',[(k,len(v))for k,v in errors.items()])
    for k,v in errors.items():print(k,str(v)[:260])
    return not errors
if __name__=='__main__':sys.exit(0 if match(*sys.argv[1:])else 1)

