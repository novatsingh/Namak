"""Application values, malformed input, file protection and distribution."""
import json,sys,subprocess as sp,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cli=[sys.executable,root/'namak.py']
def run(*args,ok=True):
    p=sp.run(args,capture_output=True,encoding='utf8',timeout=15)
    assert (p.returncode==0)==ok and 'Traceback' not in p.stderr,(args,p.stderr)
    return p.stdout.strip()
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/'app.namak'
    def expect(code,result=None):
        f.write_text('fn main(){'+code+'}',encoding='utf8')
        out=run(*cli,'run',f,ok=result is not None)
        if result is not None:assert out==result,(code,out,result)
    expect('print(trim(upper(" नमक ")) + "!");print(chars("🚀"));print(len("🚀"));','नमक!\n1\n4')
    expect('print(replace(substr("αbcδ",1,4),"b","X"));','Xcδ')
    expect('let xs=split("a b"," ");push(xs,json_text("c"));print(join(xs,"/"));','a/b/c')
    expect('let d=dict_new();put(d,"x",json_bool(true));print(as_bool(get(d,"x")));','true')
    expect('print(as_u64(json_parse("18446744073709551615")));','18446744073709551615')
    expect('print(json_kind(json_null()));print(is_u64("18446744073709551616"));','null\nfalse')
    expect('print(json_parse("[]"));')
    expect('let a=list_new();push(a,a);')
    expect('print(as_u64(json_bool(false)));')
    expect('print(json_stringify(json_parse("NaN")));')
    expect('print(substr("x",1,2));')
    expect('print(as_str(item(list_new(),0)));')
    expect('print(lower(3));')
    expect('print("oops"+1);')
    out=Path(d)/'new file.txt'
    f.write_text('fn main(){write_text(arg(0),"a");append_text(arg(0),"b");print(read_text(arg(0)));}')
    assert run(*cli,'run',f,out)=='ab'
    run(*cli,'run',f,out,ok=False)
    assert out.read_bytes()==b'ab'
    run(*cli,'build',f,ok=False)
    app=Path(d)/'contacts.pyz'
    src=root/'examples/contacts.namak'
    run(*cli,'build',src,'--app','-o',app)
    run(*cli,'build',src,'--app','-o',app,ok=False)
    assert json.loads(run(sys.executable,app))[2]==dict(id=3,name='दीया')
    assert run(sys.executable,app)==run(*cli,'run',src)
print('Application values, files, errors and portable package passed.')
