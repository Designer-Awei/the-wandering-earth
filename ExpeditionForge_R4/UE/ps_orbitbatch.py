"""Rebuild just the changed classes in the isolated sound/balance staging project."""
from core import *
import importlib
def run():
    assert E==B/'StationMix/Stage/PolarShift_R4'
    plan=ARG.split('_')
    actions={'raider','wing','vanguard','bastion','signalbank','relay'}
    assert set(plan)<=actions
    proof={}
    for step in plan:
        log('Building '+step)
        proof[step]=importlib.import_module('ps_'+step).run()
    return proof
