from bench import *
def focused(k,main):
    assert k in ("Heavy","HeavyOpen")
    # Preserve the receiver characteristic but give the first words brief priority in the combat band.
    z=eq(main,(155,-2.08,.68),(367,-.91),(1035,1.22),(2077,1.81),(3110,1.09),(5531,-.764))
    tcurve=([(0,1.84),(.189,2.75),(.41,2.71),(.707,.18),(1.326,-.19),(1.71,.63),
             (1.981,1.913),(2.225,1.013),(2.621,-.384),(2.89,.933),(3.362,.22)]
            if k=='Heavy'else[(0,1.11),(.148,2.067),(.349,2.177),(.598,1.283),
            (.857,-.12),(1.033,.873),(1.18,2.481),(1.355,1.637),(1.605,.11),(1.746,-.273),(2.286,.107)])
    z=ramp(z,tcurve)
    z=compress(z,-19.6,ratio=2.421,attack=.0056,release=.077,knee=5.13,window=.019)
    z=clip(z,-12.631,-2.093,.882)
    z=limit(z,-2.13)
    assert z.shape==main.shape
    return z
