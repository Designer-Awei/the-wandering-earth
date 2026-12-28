"""Build a requested part of the space-battle branch in its controlled copy."""
from core import *
import importlib
def run():
    assert E==B/'Bastion/Stage/PolarShift_R4',E
    items=ARG.split('_')if ARG else ['bforge','bslens','bastionsound','relay','vanguard','raider']
    done={}
    for token in items:
        task=importlib.import_module('ps_'+token)
        if hasattr(task,'ARG'):task.ARG=''
        log('BUILD '+token)
        done[token]=task.run()
        dump(B/'Bastion/Stage'/('proof_'+token+'.json'),done[token])
    return done
