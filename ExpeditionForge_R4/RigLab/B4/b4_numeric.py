"""Local scientific tools already used by the character branch. One worker for all solvers."""
import os,sys
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'CharacterLab/Iteration/Lib'))
from b4_space import *
from scipy import ndimage,spatial,optimize
from PIL import Image,ImageDraw,ImageFont

