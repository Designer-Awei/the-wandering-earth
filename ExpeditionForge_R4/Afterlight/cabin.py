"""Make editable copies for suit, cabin, radio, rescue and the base handoff. No game saves are imported here."""
from integrate import *
from datetime import datetime, timezone
SUPPORT=key('BatteryPSBuild')
QB=SUPPORT/B.name
QE=SUPPORT/LIVE.name
BASE_TAG='BatteryFilm02'
def copy(p,x,replace=False):
    assert x==x.resolve()and x.is_relative_to(SUPPORT)
    x.parent.mkdir(parents=True,exist_ok=True)
    if not x.exists()or replace:shutil.copy2(p,x)
    assert digest(p)==digest(x),x
def prepare():
    if not (SUPPORT/'freeze.json').exists():revision(SUPPORT.name,LIVE)
    w=read(SUPPORT/'freeze.json')
    before=read(key(BASE_TAG)/'freeze.json')
    for k in ['inputs','scripts']:assert w[k]==before[k],k
    needed=[*DEPS,*['Art/Visor/'+s+'.json' for s in ('field','layout','guide','transit')],
        'RigLab/B4/LinkReady','LiftIntake/Proof/Arrived_BP_LFT_Traveller.dsl']
    for f in needed:
        if (B/f).is_file():copy(B/f,QB/f)
    for src in (B/'RigLab/B4').glob('*.py'):copy(src,QB/src.relative_to(B))
    for src in (EB/'Checks').glob('Atlas_*.json'):copy(src,QB/src.relative_to(EB))
    for p in ('Checks','Logs','Data/Logic','Art/Flight','SoundLab/Cockpit','RigLab/B4/Logs','Drivers'):
        (QB/p).mkdir(exist_ok=True,parents=True)
    print('Original baseline',len(w['inputs']),len(w['scripts']),SUPPORT)
def changeover(tag):
    old=read(SUPPORT/'freeze.json')
    x=read(key(tag)/'freeze.json')
    prior=read(key(BASE_TAG)/'freeze.json')
    for spec in ['inputs','scripts']:
        for rel,h in x[spec].items():
            if h==prior[spec].get(rel):continue
            p=SUPPORT/rel
            if p.exists()and digest(p)==h:continue
            if p.exists():assert digest(p)==prior[spec][rel],p
            copy(key(tag)/rel,p,replace=True)
    print('Included film change',tag)
def build(*steps):
    for s in steps:
        assert re.fullmatch(r'[A-Za-z0-9:._-]+',s),s
        print('Host',s,flush=True)
        flags=['--gpu'] if s.split(':')[0]in ('response','glass') else []
        p=subprocess.run([sys.executable,'-B','-X','utf8','-u','host.py',s,*flags],cwd=QB,
            env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=''),
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        msg=p.stdout.decode('utf8',errors='replace')
        (QB/'Logs'/('Phase_'+s.replace(':','_')+'.txt')).write_text(msg,encoding='utf8')
        print(msg[-2800:] if p.returncode else msg[-302:],flush=True);p.check_returncode()
if __name__=='__main__':
    for cmd in sys.argv[1:]:
        if cmd=='prepare':prepare()
        elif cmd.startswith('merge:'):changeover(cmd.split(':')[1])
        else:build(cmd)
