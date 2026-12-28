"""Keep the already loaded R4 mode class while the separate B4 map is active.
A class is an asset. Never retain the world, HUD, pawn, controller or emitter.
The class also retains the existing default pawn and HUD dependencies and is
available before load-from-title as well as the normal Breach → LFT route.
"""
from b4_contract import *
KEY='LiftGameType'
def run():
    assert E in (W/'PolarShift_R4',B/'LiftIntake/Build/Sim')
    mode=load(MODE,u.Blueprint)
    initial=tool(False,'Read',mode.get_path_name(),'',True).dsl
    assert 'ReceiveBeginPlay' not in initial or KEY in initial,initial[:315]
    sess=load(BOX,u.Blueprint)
    s0={str(k)for k in BL.list_member_variable_names(sess,False)}
    defvars(sess,{KEY:(BL.get_class_reference_type(u.Object),None,'B4   Shared assets')})
    build(sess)
    assert not get(cdo(sess),KEY)
    assert s0<={str(k)for k in BL.list_member_variable_names(sess,False)}
    save(sess)
    code=form([ev('self.ReceiveBeginPlay',
        bind('tripcache',cast(BOX,g('GetGameInstance'))),
        iff(isvalid('tripcache'),putg(KEY,g('GetObjectClass',g('GetGameMode')),'tripcache')))])
    if E==W/'PolarShift_R4':graph(mode,code)
    else:
        r=tool(False,'Write',mode.get_path_name(),code,'')
        odd=[str(q)for q in r.warnings if 'was kept (writes upsert)'not in str(q)]
        assert r.revision and not odd,(r.revision,odd)
        build(mode)
    text=tool(False,'Read',mode.get_path_name(),'',True).dsl
    assert KEY in text
    assert get(cdo(mode),'default_pawn_class')==cl(HERO)
    assert get(cdo(mode),'hud_class')==cl(HUD)
    assert get(cdo(mode),'player_controller_class')==u.PlayerController.static_class()
    save(mode)
    return {'blueprint':MODE,'instance':BOX,'cache':KEY,'before':initial,'after':text}

