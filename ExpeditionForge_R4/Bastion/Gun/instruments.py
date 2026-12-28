"""Verify the moving pointer geometry at two-degree intervals in actual UE frames."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from phase_check import *
from math import sin,cos,radians
def frame(pitch,roll):
    s,c=sin(radians(pitch)),cos(radians(pitch));a,b=sin(radians(roll)),cos(radians(roll))
    return np.array([[c,s*a,-s*b],[0.,b,a],[s,-c*a,c*b]])
def run():
    case=Shape('Cockpit');dial=Shape('Needle')
    caseTree=case.tree();hands=Shape('Gloves').tree()
    rows={}
    for label,pos in zip(('Flux','Therm'),ref.NEEDLES):
        samples=[];low=np.inf
        for angle in range(int(ref.NEEDLE_RANGE[0]),int(ref.NEEDLE_RANGE[1])+1,2):
            R=frame(ref.NEEDLE_PITCH,angle);v=dial.v@R.T+pos
            t=BVHTree.FromPolygons(v.tolist(),dial.t.tolist(),all_triangles=True)
            a=t.overlap(caseTree);b=t.overlap(hands)
            assert not a and not b,(label,angle,len(a),len(b))
            # Sample every 10th vertex against the actual nearest housing.
            minD=min(caseTree.find_nearest(Vector(z))[3] for z in v[::10])
            low=min(low,minD)
            samples.append([angle,len(a),len(b),round(minD*10,5)])
        rows[label]={'samples':samples,'minimum_sampled_distance_to_case_mm':round(low*10,5)}
        print(label,len(samples),'nearest case mm',low*10)
    save(LOG/'Needles.json',{'pitch':ref.NEEDLE_PITCH,'roll':ref.NEEDLE_RANGE,'step_deg':2,'columns':['roll','case_pairs','glove_pairs','sampled_mm'],'dials':rows})
if __name__=='__main__':run()
