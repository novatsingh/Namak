"""Check both arithmetic policies in the interpreter, packaged app, Wasm and native builds."""
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
cli=[sys.executable,root/'namak.py']
def call(*args,ok=True):
    result=sp.run(args,capture_output=True,text=True,timeout=40)
    assert result.returncode==(0 if ok else 1), (args,result.stderr)
    assert 'Traceback' not in result.stderr, result.stderr
    return result

with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    src=d/'math.namak'
    def program(body):
        src.write_text('fn main(){'+body+'}',encoding='utf8')
    program('print(checked_add(true,1));')
    r=json.loads(call(*cli,'check','--json',src,ok=False).stdout)
    assert not r['ok'] and r['line']==1 and r['column']>0 and 'expected u64' in r['message']
    program('print(0-1);')
    assert call(*cli,'run',src).stdout.strip()==str(2**64-1)
    assert 'u64 overflow' in call(*cli,'run','--checked',src,ok=False).stderr
    app=d/'math.pyz'
    call(*cli,'build','--safe',src,'--app','-o',app)
    assert 'overflow' in call(sys.executable,app,ok=False).stderr
    program('print(checked_mul(6,7));print(wrapping_add(18446744073709551615,1));print(false && 0-1==2);')
    assert call(*cli,'run','--checked',src).stdout=='42\n0\nfalse\n'
    if shutil.which('node'):
        for test,expected in [('normal','42\n0\nfalse\n'),('overflow','overflow')]:
            if test=='overflow':program('print(18446744073709551615+1);')
            call(*cli,'build','--safe',src,'--web','-o',d/test)
            assert expected in call('node',root/'tests/web_runner.js',d/test/'index.html').stdout
    if sys.platform.startswith('linux') and shutil.which('gcc'):
        for i,(op,name,a,b) in enumerate([('+','add',2**64-1,1),('-','sub',0,1),('*','mul',2**63,2)]):
            for j,flags in enumerate([['--safe'],['--release','--checked'],['--release']]):
                expr='number(0)'+op+'number(1)' if j!=2 else f'checked_{name}(number(0),number(1))'
                program('print('+expr+');')
                exe=d/f'math{i}{j}'
                call(*cli,'build',src,*flags,'--link','dynamic','-o',exe)
                assert 'overflow' in call(exe,str(a),str(b),ok=False).stderr
                assert int(call(exe,'4','2').stdout)==[6,2,8][i]
        # Exercise the same C++ model used by the platform generators.
        sys.path.insert(0,str(root))
        import namak,viewgen
        model=viewgen.generate(namak.Parser('fn main(){ui_metric(decimal(0-1),"units");}',checked=True).parse())
        cpp=d/'test.cpp'
        cpp.write_text(model+'\nint main(){try{namak::fn_main();}catch(const std::overflow_error&){return 0;}return 1;}')
        call('c++','-std=c++17',cpp,'-o',d/'ui')
        call(d/'ui')
print('Arithmetic checks and structured diagnostics passed.')
