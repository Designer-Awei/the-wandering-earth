"""Run under separate headless Blender. Isolated output only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import b4_costume as c
q=c.Q/'Corrections/Sleeve'
assert 'cut'in sys.argv and not 'bib'in sys.argv
assert c.sha(q/'Apron.npz')==c.read(q/'Sleeve.json')['target']
c.SRC=q;c.FILES=q/'FBX';c.FILES.mkdir(exist_ok=True)
c.scrub();c.body()
