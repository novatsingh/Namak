"""Compile with Python alone. Use Node when available for real Wasm parity checks."""
import shutil,subprocess as sp,sys,tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
cli=[sys.executable,root/'namak.py']

def build(source,out,template=None,ok=True):
    args=[*cli,'build',source,'--web','-o',out]
    if template:args+=['--template',template]
    p=sp.run(args,capture_output=True,encoding='utf8',timeout=10)
    assert (p.returncode==0)==ok and 'Traceback' not in p.stderr,p.stderr
    if ok:assert (out/'app.wasm').read_bytes().startswith(b'\0asm\1\0\0\0')

def main():
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        f=d/'math.namak'
        f.write_text('''fn main(){
            print(18446744073709551615);
            print(18446744073709551615+1);
            print(100/3);print(100%3);
            var x=0;
            while x<5 {x=x+1;}
            print(x);
            print(true || 1/0==0);
            print(false && 1/0==0);
            print(trim(" नमक ")+" 📝");
            print("</script><b>");
            print(as_str(get(json_parse("{\\"a\\":\\"hello\\"}"),"a")));
            print(json_stringify(split("a.b",".")));
        }''',encoding='utf8')
        for source in [root/'examples/hello.namak',f]:
            out=d/source.stem
            build(source,out)
            if shutil.which('node'):
                expected=sp.check_output([*cli,'run',source],encoding='utf8')
                actual=sp.check_output(['node',root/'tests/web_runner.js',out/'index.html'],encoding='utf8',timeout=10)
                assert expected==actual,(expected,actual)
        build(f,d/'math',ok=False)
        build(root/'examples/notes.namak',d/'server',ok=False)
        build(root/'examples/web/notes.namak',d/'notes',root/'examples/web/index.html')
        print('Browser compilation and rejection checks passed.')
        print('Node Wasm parity passed.' if shutil.which('node') else 'Node missing. Skipped execution.')

if __name__=='__main__':main()
