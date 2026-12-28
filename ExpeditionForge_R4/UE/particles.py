from sector import *
def install(b):
    c=prop(b,'IceDust','Rime')
    props(c,cast_shadow=False,cast_hidden_shadow=False,receives_decals=False,hidden_in_game=True,
          absolute_location=True,absolute_rotation=True,absolute_scale=True,relative_location=V(),relative_rotation=R(),use_attach_parent_bound=False)
def begin():
    return [at('IceDust',vector(),rot(),True),
            visible('IceDust',both(me('InSpace'),ne(me('SiteId'),2)))]