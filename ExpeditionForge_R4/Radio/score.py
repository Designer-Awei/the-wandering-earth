"""Ground alarm cue. Score with the project's existing VSCO 2 CE samples.
Original score for the freight bay. Run mix.py to also print the radio calls.
"""
import sys,importlib.util
sys.dont_write_bytecode=True
from mix import *
played=set()

def bank():
    root=src.with_name('ExpeditionForge')/'Editorial'
    hashes=json.loads((d/'Cache/Reels/Fingerprint.json').read_text('utf8'))
    path=root/'orchestra.py'
    assert sha(path)==hashes['orchestra']
    for f in sorted((root/'Score/Instruments').glob('*.wav')):
        assert sha(f)==hashes[f.name]
    spec=importlib.util.spec_from_file_location('localOrchestra',path)
    bank=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bank)
    bank.AUD=lib
    played.clear()
    original=bank.sample
    def capture(tag):
        played.add(tag)
        return original(tag)
    bank.sample=capture
    return bank

def score():
    o=bank()
    # Continuing the D/E-flat, G-sharp/A cell from the unloading cue.
    # 144 bpm. Eighteen bars in two sections with a two-bar breath.
    beat=60/144
    total=30.
    ext=5.
    br=np.random.default_rng(806)
    pit=o.Mix(total+ext)
    mech=o.Mix(total+ext)
    changes=[(38,45,50),(38,45,51),(32,44,51),(33,45,50),
             (38,45,50),(38,46,53),(35,47,50),(34,46,51),
             (38,45,50),(38,46,51),(32,44,51),(33,45,52),
             (34,46,50),(36,45,51),(32,44,49),(33,45,50),
             (35,44,50),(33,45,51)]
    for bar,(low,mid,top) in enumerate(changes):
        t=bar*beat*4
        bend=float(br.uniform(-4.5,4.5))
        colour=bar%4
        swell=1.8 if 8<=bar<16 else -1.7 if bar>15 else 0.
        pit.note(t,'cb',low,1.85,-24.+swell,.04,.48,pan=.08,cents=bend)
        pit.note(t+.022,'vc',low+12,1.75,-29.+swell,.12,.52,pan=.31,cents=-bend)
        if not bar%2:
            pit.note(t+.08,'tuba',low,2.68,-28.5+swell,.13,1.08,pan=-.21,expr=[.51,.92,.77,.47])
        if bar not in (2,3,6,7):
            pit.note(t+.033,'vla',mid+12,2.01,-32.5+swell,.44,.65,pan=-.37,expr=[.55,1.06,.62,.97])
        if bar in (2,3,6,7,10,11,14,15,16):
            pit.note(t+.036,'horn',top,1.86,-27.2+swell,.129,.57,pan=-.30,expr=[.93,1.,.76,.58])
            pit.note(t+.009,'horn',mid,1.71,-31.2+swell,.203,.76,pan=.42,cents=2.7,expr=[.53,.79,1.05,.43])
        if 8<=bar<17:
            pit.note(t+.312,'vn',top+12,1.76,-33.9+swell,.322,.412,pan=-.42,cents=bend)
        phrase=[
            [(0,top),(1,top),(1.5,top+1),(2.5,mid),(3.,low+12)],
            [(0,mid),(.5,mid),(1.5,top),(2.,mid),(3.,top),(3.5,top-1)],
            [(0,top),(.5,mid),(1.5,top),(2.,top),(3.,mid)],
            [(0,mid),(1.,top),(1.5,mid),(2.,low+12),(2.5,mid),(3.5,top)],
        ][colour]
        if bar in [7,15]: phrase=phrase[:3]
        if bar>15:phrase=[(0,top),(1.5,mid),(2,top)] if bar==16 else [(0,mid)]
        for i,(q,note) in enumerate(phrase):
            start=t+beat*q+(.001 if i==0 else br.uniform(-.009,.009))
            strong=(i==0 or q==1.5 or q==3.)
            pit.note(start,'spic',note,.522,(-20.7 if strong else -25.3)+swell+br.uniform(-.82,.82),
                     .004,.179,pan=.22,cents=br.uniform(-5.,5.))
            if strong or 7<bar<16:
                pit.note(start+.009,'vst',note+12,.348,(-27. if strong else -33.1)+swell,
                         .006,.14,pan=-.36,cents=br.uniform(-5.,5.))
        # Two voices of the bass drum played in different registers, punctuated
        # by the physical sound of the loading bay instead of quantized cymbals.
        hits=[[0,1.5,3],[0,1.5,2.5,3.5],[0,1.,3.],[0,1.5,2.,2.75,3.25]][colour]
        if bar in (7,15,16,17):hits=hits[:2] if bar!=17 else [0]
        for ix,z in enumerate(hits):
            start=t+z*beat
            pit.hit(start,'bdr'+str((ix+bar)%4),(-21.9 if ix==0 else -26.7)+swell,
                    (.975 if ix==0 else 1.16)+br.uniform(-.04,.04),(-1)**ix*.137,trim=1.18)
            pit.beat(start,.51,117.,54.9,(-18.5 if ix==0 else -20.6)+swell,.026,.004,.121)
            mech.hit(start+.021,'SuitKnock',-21.1+swell,.772+br.uniform(-.04,.04),(.4 if ix%2 else -.39),trim=.196)
        if bar%4==3 or bar==17:
            pit.hit(t+beat*4-.68,'bdr2',-22.2,.614,trim=.67,reverse=True)
            mech.hit(t+beat*4-.813,'GateMotor',-17.7,.813,-.52,.788,True)
        if bar%4==0:
            mech.hit(t+.04,'HullShock',-12.7,.743,(-1)**(bar//4)*.32,1.46)
        if bar<16:
            for j in (1,4,5,7):
                mech.hit(t+j*beat/2+.012,'GateLatch',-25.6,br.uniform(1.09,1.33),br.uniform(-.62,.64),.17)
    # Preserve the alarm's two ascending tones across the cut, left of the
    # audience, leaving the centre channel to the operations team.
    for i,t in enumerate([.096,1.362,9.969,11.199,19.96,21.21,26.27]):
        loc=-.67 if i<4 else .61
        mech.beat(t,.611,543.,783.,-29.53,.288,.103,.68,loc,.141)
        mech.beat(t+.071,.541,864.,1187.,-34.9,.318,.185,.464,-loc*.47,.24)
    y=pit.mix(.328,10910.,2.16,39.)+mech.mix(.25,7280.,1.81,48.)
    # Circular room tails are part of the cue, including at the seam.
    y[:n(ext)]+=y[n(total):]
    y=y[:n(total)]
    y=pk(np.tanh(rmsset(y,-14.85)*1.39),-3.62)
    return y

def provenance():
    root=src.with_name('ExpeditionForge')/'Editorial'
    manifest=json.loads((root/'Score/Library.json').read_text('utf8'))
    assert played,'Render the score before exporting the source list'
    samples={f.name:{'sha256':sha(f),'source':manifest[f.stem]['path'],'blob':manifest[f.stem]['url']}
             for f in sorted((root/'Score/Instruments').glob('*.wav')) if f.stem in played}
    world={name:sha(lib/('S_PS_'+name+'.wav')) for name in ('GateMotor','HullShock','GateLatch','SuitKnock')}
    return dict(root='ExpeditionForge/Editorial',library='Versilian Studios / VSCO 2 Community Edition',
                terms_record='ExpeditionForge/Editorial/instruments.py',instruments=samples,
                percussion=world,orchestra_sha256=sha(root/'orchestra.py'),bars=18,bpm=144)
