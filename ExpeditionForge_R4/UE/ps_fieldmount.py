"""Keep the current mission pawn and its state. Upsert only its presentation function."""
from ps_lift import compile_part
from equipment import *
def run():
    assert W.name=='B5_Foundry' and E==W/'PolarShift_R4'
    for name in ['FieldKit','Pump','Insert']:load(BASE+'/Foundry/M_FD_'+name,u.Material)
    bp=load(HERO,u.Blueprint)
    source=B/'Data/Logic/BP_PS_Pilot.source.txt'
    original=source.read_text('utf-8')
    graph=compile_part(bp,[visual()])
    for n in ['Install','InStory','FieldKit','M_FD_Insert','M_FD_Pump','ReceiveTick','LaunchMission','FrontZone','CargoGrip','Meter']:
        assert n in graph,n
    small=source.with_name('BP_PS_Pilot.Install.txt')
    small.write_text(source.read_text('utf-8'),'utf-8')
    source.write_text(original,'utf-8')
    save(bp)
    return dict(owner=HERO,changed=['Install'],size=len(graph),source=small.name)
