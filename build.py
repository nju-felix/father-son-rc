"""Build a review copy, leaving the checked-in DD01 files unchanged."""
from pathlib import Path
import subprocess, sys, shutil
src=Path(__file__).resolve().parent/'src'
out=src/'out'
out.mkdir(exist_ok=True)
def run(*argv):
    subprocess.run(argv,cwd=src,check=True)
run(sys.executable,'model.py')
run('node','build.mjs')
if '--render' in sys.argv:
    run(sys.executable,'qa.py')
run(sys.executable,'book.py')
run(sys.executable,'ledger.py')
shutil.copyfile(src/'0.png',out/'DD01-preview.png')
run(sys.executable,'../check.py',str(out))
