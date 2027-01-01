"""Ownership transfers, lexical loans, expired handles and execution agreement."""
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import namak, ownership

def check(text, reason=None):
    try:
        program = namak.Parser(text, checked=True).parse()
        ownership.check(program)
    except namak.Error as error:
        assert reason and reason in str(error), (text, error)
    else:
        assert not reason, text

for body, error in [
    ('let a=array(2,0);move a as b;print(a[0]);','unknown'),
    ('let a=bytebuf(2,0);borrow(a,b){b[0]=1;}','invalid access'),
    ('let a=farray(2,0.0);borrow_mut(a,b){print(a[0]);}','invalid access'),
    ('let a=dict_new();let b=a;print(size(a));','after move'),
    ('let a=list_new();let b=dict_new();push(a,b);print(size(b));','after move'),
    ('let a=list_new();let b=list_new();push(a,b);let x=item(a,0);push(x,json_null());','read-only'),
    ('let a=dict_new();let x=get(a,"k");put(a,"k",json_null());','live JSON loan'),
    ('let a=list_new();if true {let b=a;}print(size(a));','after move'),
    ('let a=list_new();for i in 0..2 {let b=a;}','repeated block'),
    ('let a=list_new();push(a,a);','after move'),
    ('let p=pair(1,2);print(p);','arena handle'),
    ('print(first(1));','live pair'),
    ('let m=mark();let p=pair(1,2);rewind(m);print(second(p));','after rewind'),
    ('let m=mark();if true {rewind(m);}','this block'),
    ('let m=mark();rewind(m);rewind(m);','live mark')]:
    check('fn main(){'+body+'}',error)

check('fn f(a:jsonval)->jsonval{return item(a,0);}fn main(){}','cannot escape')
check('fn f(a:jsonval)->u64{return size(a);}fn main(){let a=list_new();print(f(a));print(size(a));}','after move')
check('fn main(){let a=list_new();if true {let x=item(a,0);}push(a,json_null());}')
check('fn main(){let p=pair(2,3);let m=mark();let k=pair(5,6);rewind(m);print(first(p));}')
check((root/'examples/contacts.namak').read_text(encoding='utf8'))

cli=[sys.executable, root/'namak.py']
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    def run(*args):
        return sp.check_output(args,timeout=30,encoding='utf8').strip()
    src=d/'probe.namak'
    for code, expected in [
            ((root/'examples/ownership.namak').read_text(), '7\n42'),
            ('fn main(){let a=farray(3,1.5);borrow_mut(a,b,1,1){b[0]=2.5;}print(a[1]);}', '2.5'),
            ('fn main(){let a=array(2,4);move a as b;borrow(b,v){print(v[1]);}drop(b);}', '4')]:
        src.write_text(code)
        assert run(*cli,'run','--strict',src)==expected
        if sys.platform=='linux':
            run(*cli,'build','--strict',src,'-o',d/'probe')
            assert run(d/'probe')==expected
    src.write_text('fn main(){let a=list_new();let b=list_new();push(a,b);let c=json_clone(item(a,0));push(c,json_u64(7));print(json_stringify(a));print(json_stringify(c));}')
    expected='[[]]\n[7]'
    assert run(*cli,'run','--strict',src)==expected
    run(*cli,'build','--strict',src,'--app','-o',d/'app.pyz')
    assert run(sys.executable,d/'app.pyz')==expected
    if shutil.which('node'):
        run(*cli,'build','--strict',src,'--web','-o',d/'web')
        assert run('node',root/'tests/web_runner.js',d/'web/index.html')==expected
print('Array moves, typed views, JSON loans, control-flow joins and arena lifetimes passed.')
