"""Layer lights remain under the named 0/1/2 hubs, with no tick cost."""
from ue_levels import *
def banks(s):
    s.asset('COR-07',folder='35_Cooling')
    for i,(key,z,r) in enumerate([('Base',-43.1,30.8),('Middle',-25.6,27.1),('Upper',-9.39,21.4)]):
        parent=s.actors[key+'Rotor']
        binding=key+'Filament'
        s.part('COR-07',binding,parent=parent,label=binding,move=True,shade=False,collide=False,folder='35_Cooling/Induction')
        for k in range(2):
            angle=(k+.163+.271*i)*pi
            p=((r+.612)*cos(angle),(r+.612)*sin(angle),1.381)
            s.lamp(key+'_Spill_'+str(k),p,(1.,.419,.116),94.-23.*i,7.18,soft=.536,parent=parent,scatter=.421)
    for k,p in [('Vent',(-36.68,-12.117,.118)),('Hot',(-34.711,8.429,-54.317))]:
        s.camera(k+'Bank',(p[0]+6.,p[1]+12.076,p[2]+4.811),p,63.)
    s.camera('Crown',(-19.,.631,5.134),(2.,1.731,56.119),87.)
    s.camera('Steam',(-42.61,2.721,4.834),(-36.341,11.601,4.821),76.)
    s.camera('Shunt',(-27.4,6.11,-4.371),(-23.732,5.911,-8.089),62.)
    s.camera('Hydraulic',(-20.176,10.562,-5.863),(-22.506,5.007,-7.816),58.)
    s.camera('Machinery',(-21.197,11.783,-5.123),(-22.371,5.321,-8.361),71.)
