"""Strict imports, effect declarations, build plans and hardened Linux executable."""
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
def run(*args,ok=True):
    r=sp.run([sys.executable,root/'namak.py',*args],capture_output=True,text=True,timeout=40)
    assert r.returncode==(0 if ok else 1) and 'Traceback' not in r.stderr,(args,r.stderr)
    return r

with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    src=d/'app.namak'
    mod=d/'stock.namak'
    src.write_text('import stock;\nfn main(){print(stock());}\n',encoding='utf8')
    mod.write_text('fn stock()->u64{return 42;}',encoding='utf8')
    for flag in ['--strict','--locked']:
        assert 'lock' in run('check',flag,src,ok=False).stderr
    run('lock',src)
    assert run('run','--strict',src).stdout.strip()=='42'
    mod.write_text('fn stock()->u64{return 43;}',encoding='utf8')
    assert 'differ from lock' in run('run','--strict',src,ok=False).stderr
    src=d/'effects.namak'
    for body,group in [
        ('print(read_text("data"));','read'),('write_text("a","b");','write'),
        ('print(http_get("https://example.org"));','network'),('listen(0);','listen'),
        ('print(sql_exec("db","SELECT 1",list_new()));','database'),
        ('print(ui_state());','storage')]:
        src.write_text('fn main(){'+body+'}')
        assert '--allow '+group in run('check','--strict',src,ok=False).stderr
        run('check','--strict','--allow',group,src)
        run('check','--allow',group,src,ok=False)
    src.write_text('fn read_hidden()->str{return read_text("file");}fn main(){print(1);}')
    assert '--allow read' in run('check','--strict',src,ok=False).stderr
    run('check','--strict','--allow','storage',root/'examples/ui/folio.namak')
    if sys.platform=='linux':
        binary=d/'native'
        p=run('build','--strict','--allow','read',root/'examples/lines.namak',
              '--show-plan','--cc','gcc','-o',binary)
        plan=json.loads(p.stderr.splitlines()[0])
        assert plan['checked'] and plan['strict'] and plan['allow']==['read']
        assert sp.check_output([binary,root/'examples/meter.csv']).strip()==b'4'
        if shutil.which('readelf'):
            elf=sp.check_output(['readelf','-W','-h','-l','-d',binary],text=True)
            assert 'DYN' in elf and 'GNU_RELRO' in elf and 'BIND_NOW' in elf
            assert 'RWE' not in next(l for l in elf.splitlines() if 'GNU_STACK' in l)
print('Module locks, six host permission groups and strict build checks passed.')

# Check the proof independently of generated machine code and preserve traps.
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    src=d/'counts.namak'
    for init,body,can_elide in [
        ('0','if i==0 { n=n+1; }',True),
        ('1','n=n+1;',False),
        ('0','n=n+1; n=n+1;',False),
        ('0','for j in 0..2 { n=n+1; }',False),
        ('0','n=n+2;',False),
        ('0','if i==1 {n=18446744073709551615;} n=n+1;',False)]:
        src.write_text('fn main(){var n='+init+';for i in 0..2 {'+body+'}print(n);}')
        code=run('emit','--strict',src).stdout
        assert ('namak_checked_add(' in code.split('int main(')[-1]) != can_elide, code[-540:]
    if sys.platform=='linux':
        run('build','--strict',src,'-o',d/'counts')
        failure=sp.run([d/'counts'],capture_output=True,timeout=5)
        assert failure.returncode==1 and b'overflow' in failure.stderr
print('Bounded increments retain necessary overflow checks.')
