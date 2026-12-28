"""Blueprint source helpers. Arithmetic pin types remain explicit in the generated DSL."""
from core import *
def q(x):return '"'+str(x)+'"'
def ref(r):return q(r+'.'+r.rsplit('/',1)[1])
def f(v):
    if isinstance(v,str):return v
    if isinstance(v,bool):return 'true'if v else 'false'
    if isinstance(v,int):return str(v)
    return str(round(float(v),8))
def l(x):return '`'+str(x)+'`'
def join(z):return ' '.join(map(f,z))
def sx(head,*x):return '('+head+(' '+join(x) if x else '')+')'
def call(head,*x):return sx(l(head),*x)
def m(name,*x):return call('KismetMathLibrary.'+name,*x)
def sysop(name,*x):return call('KismetSystemLibrary.'+name,*x)
def g(name,*x):return call('GameplayStatics.'+name,*x)
def user(name,*x):return call('self.'+name,*x)
def me(n):return user(n)
def put(k,x):return sx('set',l('self.'+k),x)
def seton(cls,obj,n,val):return sx('set',l(cls+'.'+n),obj,val)
def bind(k,v):return sx('bind',k,v)
def iff(e,yes,no=None):
    if isinstance(yes,str):yes=[yes]
    if isinstance(no,str):no=[no]
    return sx('if',e,*yes,*([sx('else',*no)]if no else []))
def entry(kind,label,*statements):return '('+kind+' '+l(label)+'\n    '+'\n    '.join(str(v)for v in statements if v)+')'
def fn(name,*s):return entry('fn',name,*s)
def ev(name,*s):return entry('event',name,*s)
def kw(k,v):return ':'+l(k)+' '+f(v)
def struct(**kwd):return sx('struct',*(kw(k,v)for k,v in kwd.items()))
def key(k):return struct(KeyName=q(k))
def pin(name,*s):return sx(':'+l(name),*s)
def onkey(k,press,release=None):
    return ev('Key|'+k,pin('Pressed',*press),pin('Released',*release)if release else '')
def vector(x=0.,y=0.,z=0.):return m('MakeVector',x,y,z)
def tuple3(x=0.,y=0.,z=0.):return '('+join([x,y,z])+')'
def rot(p=0.,y=0.,r=0.):return m('MakeRotator',r,p,y)
def color(r,g,b,a=1.):return m('MakeColor',r,g,b,a)if any(isinstance(x,str)for x in (r,g,b,a)) else struct(R=r,G=g,B=b,A=a)
def cast(cls,v):return sx('cast',l(cls),v)
def pc():return g('GetPlayerController',0)
def pressed(k):return call('PlayerController.IsInputKeyDown',pc(),key(k))
def plus(*x):return sx('+',*x)
def minus(*x):return sx('-',*x)
def mul(*x):return sx('*',*x)
def div(*x):return sx('/',*x)
def gt(x,y):return sx('>',x,y)
def ge(x,y):return sx('>=',x,y)
def lt(x,y):return sx('<',x,y)
def le(x,y):return sx('<=',x,y)
def eq(x,y):return sx('==',x,y)
def ne(x,y):return sx('!=',x,y)
def both(*x):return sx('and',*x)
def either(*x):return sx('or',*x)
def inv(e):return sx('not',e)
def clamp(v,a=0.,b=1.):return m('FClamp',v,a,b)
def mix(a,b,t):return m('Lerp',a,b,t)
def choose(flag,yes,no):return m('SelectFloat',yes,no,flag)
def ist(value,items):return either(*(eq(value,q0)for q0 in items))
def defvars(obj,vars):
    names=set(str(v)for v in BL.list_member_variable_names(obj,False))
    for label,row in vars.items():
        if label not in names:mkvar(obj,label,row[0],*(row[2:]if len(row)>2 else []))
def functions(obj,names):
    for k in names:
        if not BL.find_graph(obj,k):assert BL.add_function_graph(obj,k)
def newbp(path,cls):return new(path,u.Blueprint,props(u.BlueprintFactory(),parent_class=cls))
def setupbp(path,cls,params,funcs=()):
    b=newbp(path,cls)
    defvars(b,params);functions(b,funcs);build(b)
    return b
def defaults(bp,values):return props(cdo(bp),**{k:v[1]for k,v in values.items() if v[1]is not None})
def sub(bp,name,cls,parent='',create=True):
    ss=u.get_engine_subsystem(u.SubobjectDataSubsystem);lib=u.SubobjectDataBlueprintFunctionLibrary
    children=list(ss.k2_gather_subobject_data_for_blueprint(bp))
    handle=children[0]if not parent else None
    for h in children:
        d=lib.get_data(h)
        n=str(lib.get_variable_name(d))
        if n==parent and parent:handle=h
        if n!=name:continue
        try:o=lib.get_object_for_blueprint(d,bp)
        except Exception:o=None
        if not isinstance(o,cls):o=lib.get_object(d)
        assert isinstance(o,cls),(n,cls,o)
        return o
    assert create and handle,(name,parent,[str(lib.get_variable_name(lib.get_data(h)))for h in children])
    params=props(u.AddNewSubobjectParams(),parent_handle=handle,new_class=cls,blueprint_context=bp)
    h,err=ss.add_new_subobject(params)
    assert lib.is_handle_valid(h),str(err)
    assert ss.rename_subobject(h,name),name
    build(bp)
    return sub(bp,name,cls,parent,False)
def animation(name,vs):
    a=new(name,u.AnimBlueprint,props(u.AnimBlueprintFactory(),target_skeleton=load(SKEL),preview_skeletal_mesh=load(MESH),parent_class=u.AnimInstance))
    defvars(a,vs);build(a)
    return a
