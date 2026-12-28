"""Fast traversal-only rebuild for QA iterations between complete builds."""
from core import *
from storyorbit import orbit_functions
from actions import form
def run():
    hero=load(HERO);fns=orbit_functions()
    if ARG=='gear':
        from equipment import resolve,fire
        fns.extend([resolve(),fire()])
    before=tool(False,'Read',hero.get_path_name(),'',True).dsl
    s=tool(False,'Write',hero.get_path_name(),form(fns),'')
    errors=[str(w)for w in s.warnings if 'was kept (writes upsert)'not in str(w)]
    assert s.revision and not errors,errors[:6]
    build(hero)
    after=tool(False,'Read',hero.get_path_name(),'',True).dsl
    assert len(after)>len(before)*.99
    save(hero)
    return dict(methods=len(fns),before=len(before),after=len(after))

