from ps_models import *
def run():
    obj=tex('T_PS_Marks',F,renew=True)
    return dict(name=obj.get_name(),width=obj.blueprint_get_size_x())
