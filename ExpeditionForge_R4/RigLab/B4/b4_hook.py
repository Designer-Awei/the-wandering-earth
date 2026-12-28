"""Test adapter in the disposable copy. No mission logic or original project packages are touched."""
from core import *
from b4_workspace import Q,J
import re,dsl,b4_passenger as suit
from b4_assets import AB07,CLOTH,LENS,names
TRAVEL='/Game/Polar/B4/Gameplay/LFT/BP_LFT_Traveller'
def run():
    assert E.resolve()==J.resolve()
    assert (Q/'Arrived/Arrived_BP_LFT_Traveller.dsl').is_file()
    bp=load(TRAVEL,u.Blueprint);opts={}
    suit.install(bp,TRAVEL,opts)
    if 'full'in ARG:
        def shell():
            return suit.fn('SH07Visibility',
                suit.bind('external',suit.ne(suit.me('LensIndex'),0)),
                *(suit.iff(suit.isvalid(suit.me(k)),suit.call('Actor.SetActorHiddenInGame',suit.me(k),True))for k in suit.HOLD07),
                suit.visible(suit.BODY07,True),suit.visible(suit.SLEEVE07,False),
                suit.visible(suit.CAP07,'external'),suit.visible(suit.VEST07,'external'))
        suit.present07=shell
    funcs=suit.functions(opts)
    baseline=(Q/'Arrived/Arrived_BP_LFT_Traveller.dsl').read_text('utf8').strip()
    events=re.split(r'(?m)^(?=\((?:event|fn) )',baseline)
    begin=next(e.strip()for e in events if e.startswith('(event '+dsl.l('self.ReceiveBeginPlay')))
    tick=next(e.strip()for e in events if e.startswith('(event '+dsl.l('self.ReceiveTick')))
    assert begin.endswith('true))') and tick.endswith('ManualCamera'+dsl.l('')[:1]+')))'),(begin[-96:],tick[-96:])
    begin=begin[:-1]+'\n  '+dsl.user('SH07Pose')+')'
    tick=tick[:-2]+'\n    '+dsl.user('SH07Pose')+'))'
    dsl.functions(bp,[k.split(chr(96))[1]for k in funcs]);build(bp)
    total='\n\n'.join([begin,tick,*funcs])+'\n'
    out=graph(bp,total,False,False)
    assert all(dsl.l(k.split(chr(96))[1])in out for k in funcs)
    assert out.count(dsl.l('self.SH07Pose'))==2,out.count(dsl.l('self.SH07Pose'))
    save(bp)
    return dict(hero=TRAVEL,source_chars=len(total),compiled_chars=len(out),morphs=[names(load(n))for n in (CLOTH,LENS)],abp=cl(AB07).get_name())

