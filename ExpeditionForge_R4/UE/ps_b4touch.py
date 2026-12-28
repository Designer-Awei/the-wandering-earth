from core import *
from b4_contract import confirm
from actions import form
def run():
    from storylog import readlog,writelog
    from story import start
    from b4_contract import firelock,ASCENT
    from sector import replay
    fs=[confirm(),readlog(),writelog(),start(),firelock(),replay()]
    b=load(HERO)
    before=tool(False,'Read',b.get_path_name(),'',True).dsl
    s=tool(False,'Write',b.get_path_name(),form(fs),'')
    unexpected=[str(w)for w in s.warnings if 'was kept (writes upsert)'not in str(w)]
    assert s.revision and not unexpected,unexpected
    build(b)
    after=tool(False,'Read',b.get_path_name(),'',True).dsl
    assert ASCENT in after and '/Game/Polar/B4/Maps/Levels/L_LFT' not in after and 'TransferLife' in after
    assert set(x.split(chr(96))[1]for x in after.splitlines()if x.startswith('(fn '))==set(x.split(chr(96))[1]for x in before.splitlines()if x.startswith('(fn '))
    (B/'Data/Logic/BP_PS_Pilot.graph.txt').write_text(after,encoding='utf8')
    save(b)
    return dict(methods=len(fs),before=len(before),after=len(after))
