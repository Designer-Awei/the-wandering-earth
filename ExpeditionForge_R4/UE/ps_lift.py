from b4_rider import *
def compile_part(b,funcs,p=None):
    name=b.get_name()
    source=form(funcs)
    root=B/'Data/Logic'
    (root/(name+'.source.txt')).write_text(source,encoding='utf-8')
    if p is not None:defvars(b,p)
    functions(b,[k.split('`')[1]for k in funcs if k.startswith('(fn ')])
    build(b)
    r=tool(False,'Write',b.get_path_name(),source,'')
    unexpected=[str(w)for w in r.warnings if 'was kept (writes upsert)'not in str(w)]
    assert r.revision and not unexpected,(name,unexpected[:6])
    build(b)
    if p is not None:defaults(b,p)
    out=tool(False,'Read',b.get_path_name(),'',True).dsl
    (root/(name+'.graph.txt')).write_text(out,encoding='utf-8')
    return out
def run():
    assert E==W/'PolarShift_R4'
    b=load(TRAVELLER,u.Blueprint)
    p={}
    columns(p)
    extra=[]
    use_passenger=(B/'RigLab/B4/LinkReady').is_file()
    if use_passenger:
        sys.path.insert(0,str(B/'RigLab/B4'))
        import b4_passenger as sh
        options={}
        sh.install(b,TRAVELLER,options)
        for n in (sh.BODY07,sh.SLEEVE07):
            mesh=sh.sub(b,n,u.SkeletalMeshComponent,sh.BODY07 if n==sh.SLEEVE07 else '')
            assert list(get(mesh,'skin_cache_usage'))==[u.SkinCacheUsage.ENABLED]
        ini=(E/'Config/DefaultEngine.ini').read_text('utf-8-sig')
        assert all(row in ini.splitlines()for row in ('r.SkinCache.CompileShaders=1','r.SkinCache.DefaultBehavior=0'))
        extra=fit_aisle(sh.functions(options))
    fs=methods(use_passenger)+extra
    out=compile_part(b,fs,p)
    assert all('`'+n+'`'in out for n in parts())
    assert 'GetActorOfClass' not in out and ARRIVAL in out and ASCENT in out
    assert all('S_LFT_'+f in out for f in ('Departure','Transfer','Berth','Air','Ratchet','Unseal')if 'S_LFT_'+f in BASELINE.read_text(encoding='utf-8'))
    save(b)
    return dict(bp=TRAVELLER,functions=len(fs),passenger=use_passenger,graph=len(out),handoff=ARRIVAL,tags=BRIDGE)

