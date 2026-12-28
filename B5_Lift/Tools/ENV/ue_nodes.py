"""Small build-time helpers for authored native K2 graphs in UE 5.9.
Run editor scripts with -EnablePlugins=BlueprintToolsets. Nothing from this
module, Python or the editor toolset is loaded by the player.
"""
import unreal as u

B=u.BlueprintToolset
E=u.EditorAssetLibrary
PATH='/Game/TWE/Gameplay/LFT/'
KM='KismetMathLibrary.'
GS='GameplayStatics.'
KML='KismetMaterialLibrary.'

def asset(name):
    return name+'.'+name.rsplit('/',1)[-1]

def literal(v):
    if isinstance(v,bool):return 'true' if v else 'false'
    if isinstance(v,(tuple,list)):return ','.join(str(a) for a in v)
    if isinstance(v,float):return format(v,'.9g')
    return str(v)

class Pin:
    def __init__(self,node,key='ReturnValue'):
        self.node=node
        self.key=key
    def at(self,key):return Pin(self.node,key)
    def find(self,out=True):
        d=B.get_node_infos([self.node])[0]
        choices=d.output_pins if out else d.input_pins
        for p in choices:
            if str(p.name)==self.key:return p.pin_id
        raise ValueError((self.node.get_name(),self.key,[str(p.name) for p in choices]))

class Graph:
    def __init__(self,owner,name='EventGraph'):
        self.owner=owner
        self.graph=B.get_graph(owner.bp,name)
        self.pos=0
        self.flow=None
        if name!='EventGraph':
            self.flow=Pin(next(n for n in B.find_nodes(self.graph) if n.get_name().startswith('K2Node_FunctionEntry')),'then')
    def event(self,key,y=0):
        n=B.add_event(self.owner.bp,key,u.IntPoint(0,y))
        self.flow=Pin(n,'then')
        return self.flow
    def node(g,ref,**args):
        g.pos+=1
        r=Pin(B.create_node(g.graph,ref,u.IntPoint(g.pos%10*368,g.pos//10*252)))
        # Feed linked pins first, so promotable operators become typed.
        for key,v in sorted(args.items(),key=lambda pair:not isinstance(pair[1],Pin)):
            if v is None:continue
            try:
                if isinstance(v,Pin):B.connect_pins(v.find(),r.at(key).find(False))
                else:B.set_pin_value(r.at(key).find(False),literal(v))
            except Exception as e:raise ValueError(f'{g.graph.get_name()}: {ref} -> {key} <- {v}') from e
        return r
    def do(g,ref,**args):
        if not g.flow:raise ValueError('No execution pin for '+ref)
        n=g.node(ref,execute=g.flow,**args)
        g.flow=n.at('then')
        return n
    def guard(g,test,yes=True):
        n=g.do('|IfThenElse',Condition=test)
        g.flow=n.at('then' if yes else 'else')
        return n.at('else' if yes else 'then')
    def call(g,*funcs):
        for key in funcs:g.do('self.'+key)
    def get(g,key):
        return g.node('self.'+key).at(key)
    def put(g,key,v):
        return g.do('set self.'+key,**{key:v}).at('Output_Get')
    def k(g,name,**p):return g.node(KM+name,**p)
    def op(g,name,a,b):return g.k(name,A=a,B=b)
    def add(g,a,b):return g.op('Add_DoubleDouble',a,b)
    def sub(g,a,b):return g.op('Subtract_DoubleDouble',a,b)
    def mul(g,a,b):return g.op('Multiply_DoubleDouble',a,b)
    def lt(g,a,b):return g.op('Less_DoubleDouble',a,b)
    def ge(g,a,b):return g.op('GreaterEqual_DoubleDouble',a,b)
    def eq(g,a,b):return g.op('EqualEqual_IntInt',a,b)
    def both(g,a,b):return g.op('BooleanAND',a,b)
    def either(g,a,b):return g.op('BooleanOR',a,b)
    def no(g,a):return g.k('Not_PreBool',A=a)
    def select(g,test,a,b):return g.k('SelectFloat',bPickA=test,A=a,B=b)
    def choose(g,test,a,b):return g.k('SelectInt',bPickA=test,A=a,B=b)
    def vec(g,x,y,z):return g.k('MakeVector',X=x,Y=y,Z=z)
    def rot(g,p,y,r=0.):return g.k('MakeRotator',Pitch=p,Yaw=y,Roll=r)
    def saturate(g,v,a=0.,b=1.):return g.k('FClamp',Value=v,Min=a,Max=b)
    def mix(g,a,b,t):return g.k('Lerp',A=a,B=b,Alpha=t)
    def vmix(g,a,b,t):return g.k('VLerp',A=a,B=b,Alpha=t)
    def turn(g,a,b,t):return g.k('RLerp',A=a,B=b,Alpha=t,bShortestPath=True)
    def follow(g,a,b,speed):return g.k('FInterpTo',Current=a,Target=b,DeltaTime=g.get('StepTime'),InterpSpeed=speed)
    def range(g,v,a,b,c=0.,d=1.):return g.k('MapRangeClamped',Value=v,InRangeA=a,InRangeB=b,OutRangeA=c,OutRangeB=d)
    def ease(g,v,a=0.,b=1.):
        x=g.range(v,a,b)
        return g.mul(g.mul(x,x),g.mix(3.,1.,x))
    def pc(g):return g.node(GS+'GetPlayerController')
    def down(g,name,tap=False):
        what='WasInputKeyJustPressed' if tap else 'IsInputKeyDown'
        return g.node('PlayerController.'+what,self=g.pc(),Key=name)
    def axis(g,p,n):
        return g.sub(*[g.k('Conv_BoolToDouble',InBool=g.down(k)) for k in (p,n)])
    def actor(g,tag):
        raw=g.do(GS+'GetAllActorsWithTag',Tag=tag)
        return g.node('|GetArrayItem',Array=raw.at('OutActors')).at('Output')
    def look(g,r):g.do('Controller.SetControlRotation',self=g.pc(),NewRotation=r)
    def eye(g):return g.node('Controller.GetControlRotation',self=g.pc())
    def here(g):return g.node('self.K2_GetActorLocation')
    def locate(g,p):g.do('self.K2_SetActorLocation',NewLocation=p)
    def play(g,sound,gain=1.,pitch=1.):
        g.do(GS+'PlaySound2D',Sound=asset(PATH+'Audio/'+sound),VolumeMultiplier=gain,PitchMultiplier=pitch,bIsUISound=False)

class Writer:
    """Rebuild only the named, generated graphs. Preserve the class identity."""
    def __init__(self,name,parent,functions=(),variables=None):
        assert name.startswith('BP_LFT_')
        self.name=name
        path=PATH+name
        self.bp=E.load_asset(path) if E.does_asset_exist(path) else B.create(PATH.rstrip('/'),name,parent)
        old={g.get_name():g for g in B.list_graphs(self.bp)}
        self.owned=('EventGraph',*functions)
        for key in self.owned:
            if key in old:
                for n in list(B.find_nodes(old[key])):
                    if n.get_class().get_name() not in ('K2Node_FunctionEntry','K2Node_FunctionResult','K2Node_Event'):
                        B.delete_node(n)
            else:B.add_function_graph(self.bp,key,None)
        known={str(v.name) for v in B.list_variables(self.bp,None,None)}
        for kind,keys in (variables or {}).items():
            for k in keys.split():
                if k in known:continue
                if isinstance(kind,str):B.add_variable(self.bp,k,kind)
                else:B.add_object_variable(self.bp,k,kind)
        self.compile()
    def graph(self,key='EventGraph'):return Graph(self,key)
    def compile(self):
        out=list(B.compile_blueprint(self.bp))
        if out:raise RuntimeError(str((self.name,out[:12])))
        return self.bp.generated_class()
    def save(self,defaults=None):
        for key in self.owned:
            g=B.get_graph(self.bp,key)
            if len(B.find_nodes(g))>2:B.arrange_graph_layered(g,[])
        cls=self.compile()
        if defaults:
            cdo=u.get_default_object(cls)
            cdo.modify()
            cdo.set_editor_properties(defaults)
        self.bp.modify()
        if not E.save_loaded_asset(self.bp,False):raise IOError('Save failed '+self.name)
        u.log('TWE_NATIVE_BLUEPRINT '+self.name+' nodes='+str(sum(len(B.find_nodes(B.get_graph(self.bp,key))) for key in self.owned)))
        return cls
