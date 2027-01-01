"""Check arithmetic outcomes, including overflows. Rust returns None where Namak stops."""
from pathlib import Path
import random
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import namak
import contextlib
import io

rng=random.Random(2800)
limits=[0,1,2,2**32-1,2**32,2**63,2**64-2,2**64-1]
pairs=[(a,b) for a in limits for b in limits]
pairs.extend((rng.getrandbits(bits),rng.getrandbits(bits)) for bits in (32,64) for i in range(128))
print(sp.check_output(['rustc','--version'],text=True).strip())
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    sp.run(['rustc',root/'tests/reference.rs','-O','-o',d/'reference'],check=True)
    stdin=''.join(f'{a} {b}\n' for a,b in pairs)
    expected=sp.check_output([d/'reference'],input=stdin,text=True).splitlines()
    assert len(expected)==len(pairs)*3
    for i,op in enumerate('+-*'):
        source='fn main(){print(number(0)'+op+'number(1));}'
        file=d/'arith.namak'
        file.write_text(source)
        program=namak.Parser(source,checked=True).parse()
        exe=d/'native'
        sp.run([sys.executable,root/'namak.py','build','--strict',file,'-o',exe],check=True)
        for (a,b),answer in zip(pairs,expected[i::3]):
            args=[str(a),str(b)]
            stream=io.StringIO()
            try:
                with contextlib.redirect_stdout(stream):
                    namak.Interpreter(program,args).run()
                got=stream.getvalue().strip()
            except namak.Error as err:
                if 'u64 overflow' not in str(err):raise
                got='overflow'
            assert got==answer,(a,op,b,got,answer)
            p=sp.run([exe,*args],capture_output=True,text=True,timeout=5)
            if answer=='overflow':
                assert p.returncode==1 and 'u64 overflow' in p.stderr
            else:
                assert p.returncode==0 and p.stdout.strip()==answer
print(f'{len(expected)} Rust checked arithmetic outcomes matched in both Namak engines.')
