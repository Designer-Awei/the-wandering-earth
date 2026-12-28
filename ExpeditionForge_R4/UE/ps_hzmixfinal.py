"""Confirm the local distribution sound source for every cue in both chapters."""
from core import *
import urgentradio as radio
def run():
    report={'transfer':radio.install_haul('HaulLift'),'room':radio.install_bed()}
    recorded=read(B/'Radio/Imported.json')
    report['checks']={}
    for k,meta in read(B/'Radio/Mix.json')['prints'].items():
        n=recorded[k]
        if k!='Reel21' and meta['sha256']!=n.get('source_sha256'):
            radio.install(k)
            n=read(B/'Radio/Imported.json')[k]
        if k!='Reel21':
            report['checks'][k]=n.get('source_sha256')==meta['sha256']
    recorded=read(B/'Radio/Imported.json')
    for k,meta in read(B/'Radio/Haul.json')['prints'].items():
        report['checks'][k]=recorded[k]['source_sha256']==meta['sha256']
    assert all(report['checks'].values()),report
    return report
