from freeze import *
def prepare():
    table=read(D/'Squads/CopyList.json')
    for entry in table['items']:
        a=B/table['private']/entry['copy']; b=S/entry['copy']
        assert a.parent==(D/'Squads/Sandbox/PolarShift_R4/Content/Polar/Character/EVA')
        assert b.name in ('SK_PS_CordRed.uasset','SK_PS_CordBlue.uasset')
        assert digest(a)==entry['sha256'] and digest(S/entry['source'])==entry['source_sha256']
        b.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(a,b)
        assert digest(b)==entry['sha256']
        print(b.name,b.stat().st_size)
if __name__=='__main__':prepare()
