"""Probe boundary continuity and curved vessel silhouette using the same visibility query as play."""
from core import *
from sector import FOE,LINK
from sites import *
class Case:
    def __init__(self,r):
        self.r=r;self.tests={};self.queries=[]
        r.doc.update(assertions=self.tests,probes=self.queries)
    def prepare(self):self.foe=cl(FOE);self.link=cl(LINK)
    def enter(self):
        self.crew=list(u.GameplayStatics.get_all_actors_of_class(self.r.world,self.foe))
        self.nodes=list(u.GameplayStatics.get_all_actors_of_class(self.r.world,self.link))
        self.r.drive()
    def frame(self,n,t):
        if n!=8:return
        def check(label,c,val):
            self.tests[label]=[bool(c),val]
        def sweep(from_,to_):
            h=u.SystemLibrary.line_trace_single(self.r.world,V(*from_),V(*to_),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,self.crew+[self.r.pawn],u.DrawDebugTrace.NONE,True)
            if h:
                if not self.queries:self.r.doc.update(first_hit=str(h)[:570],access=dir(h))
                hit=h.to_tuple() if hasattr(h,'to_tuple')else h.break_hit_result() if hasattr(h,'break_hit_result')else tuple(h)
                if hit[0]:
                    a=hit[9]
                    lab=a.get_actor_label() if a else 'unknown'
                    self.queries.append([from_,to_,lab,xyz(hit[5]),xyz(hit[6])])
                    return lab,xyz(hit[5]),xyz(hit[6])
            self.queries.append([from_,to_,'clear']);return 'clear',[0]*3,[0]*3
        check('beacons',len(self.nodes)==3,len(self.nodes))
        for i,(lo,hi) in enumerate(ORB_BOUNDS):
            for s,v in enumerate((lo,hi)):
                src=[5840.,-1460.,-1888.];dst=src[:]
                src[i]=v+(-170. if s else 170.);dst[i]=v+(70. if s else -70.)
                lab,q,_=sweep(src,dst)
                check('bound_'+str(i)+str(s),'Bound'in lab and abs(q[i]-v)<2.,[lab,q[i],v])
        for i,(p,d)in enumerate(HULL):
            # Radial sweep 32 degrees off each flat cardinal. An axis-aligned box would return a vertical normal.
            k=0 if d[0]<d[1]else 1
            for s in [-1.,1.]:
                start=list(p);start[k]+=s*d[k]*.35;start[2]+=d[2]*.70
                lab,q,v=sweep(start,p)
                radius=math.sqrt(((q[k]-p[k])/d[k])**2+((q[2]-p[2])/d[2])**2)
                check('barrel_'+str(i)+'_'+str(int(s)),('Unit'+str(i))in lab and abs(v[k])>.074 and .375<radius<.534,[lab,radius,v])
        for i,p in enumerate(LINKS):
            lab,q,_=sweep([p[0]-123.,p[1],p[2]],p)
            check('guard_'+str(i),'Signal_guard'in lab and abs(q[0]-p[0]+35.5)<2.,[lab,q])
        errors=[k for k,z in self.tests.items() if not z[0]]
        self.r.doc.update(errors=errors)
        assert not errors,errors
        return True
