"""Exercise strict ownership diagnostics and the optional Linux console worker."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
def run(*args, ok=True):
    p=sp.run([sys.executable,root/'namak.py',*args],capture_output=True,text=True,timeout=12)
    assert p.returncode==(0 if ok else 1) and 'Traceback' not in p.stderr, (args,p)
    return (p.stdout if ok else p.stderr).strip()

with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/'stock.namak'
    for program,diagnostic in [
        ('fn main(){let a=array(3,1);let b=a;print(b[0]);}','cannot copy'),
        ('fn main(){let a=bytebuf(3,1);let b=a;}','cannot copy'),
        ('fn main(){let a=farray(3,1.0);for n in a {a[0]=n;}}','read-only'),
        ('fn f(a:array,b:array)->u64{return a[0]+b[0];}fn main(){let a=array(2,0);print(f(a,a));}','duplicate mutable'),
        ('fn f(a:array)->u64{return a[0];}fn main(){let a=array(2,0);for n in a {print(f(a));}}','cannot lend'),
        ('fn f(n:u64)->u64{return f(n);}fn main(){print(0);}','recursion')]:
        src.write_text(program)
        run('check',src)
        assert diagnostic in run('check','--strict',src,ok=False)
    run('check','--strict',root/'examples/borrow.namak')
    assert run('run','--strict',root/'examples/lifetime.namak')=='1\n2'
    src.write_text('fn main(){let a=array(2,0);drop(a);print(a[0]);}')
    assert 'unknown' in run('check','--strict',src,ok=False)
    src.write_text('fn main(){let a=array(3,1);borrow_mut(a,v){v[0]=2;}print(a[0]);}')
    assert run('run','--strict',src)=='2'
    if sys.platform=='linux':
        assert run('isolate',src)=='2'
        assert run('isolate',root/'examples/hello.namak')=='Hello from Namak!\n6765'
        for body,reason in [('print(0-1);','overflow'),('print(read_text("example"));','unavailable'),
                            ('print(number(0));','unavailable'),('for i in 0..20000 {print(123);}','32 KiB')]:
            src.write_text('fn main(){'+body+'}')
            assert reason in run('isolate',src,ok=False)
        src.write_text('fn main(){while true {}}')
        assert 'limit' in run('isolate','--seconds','1',src,ok=False)
        src.write_text(' '*65537)
        assert '64 KiB' in run('isolate',src,ok=False)
        assert '64..1024' in run('isolate','--memory-mib','0',src,ok=False)
    else:
        assert 'requires Linux' in run('isolate','--engine','linux',src,ok=False)
print('Strict ownership and platform-specific isolation policy passed.')
