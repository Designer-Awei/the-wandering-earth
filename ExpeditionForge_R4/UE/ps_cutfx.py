from ps_vapor import *
def run():
    import ps_audio
    report=ps_audio.run()
    names=[k for k in report if k.startswith('S_PS_D17')]
    assert len(names)==14,len(names)
    return dict(sounds={k:report[k]for k in names},shaders=[flip(k).get_path_name()for k in ('D17Break','D17Spall')])
