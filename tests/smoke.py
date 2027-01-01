"""Exercise imports and check native output against the interpreter."""
import subprocess as sp,sys,tempfile,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
cli=[sys.executable,"namak.py"]
def read(*cmd):
    return sp.check_output(cmd,text=True).splitlines()
assert read(*cli,"--version")==["Namak "+Path("VERSION").read_text().strip()]
assert read(*cli,"run","examples/hello.namak")==["Hello from Namak!","6765"]
assert read(*cli,"run","examples/meter.namak","examples/meter.csv")==["2","1","5015","4215"]
with tempfile.TemporaryDirectory() as folder:
    exe=Path(folder)/"hello"
    sp.run(cli+["build","examples/hello.namak","--cc","gcc","--link","dynamic","-o",exe],check=True)
    assert read(exe)==read(*cli,"run","examples/hello.namak")
print("Passed interpreter, imports, native build and output parity.")
