"""Run on Linux using Python 3.11+ and GCC."""
import subprocess as sp,os,sys,tempfile,socket,json,time
from pathlib import Path as P
os.chdir(P(__file__).resolve().parents[1])
def run(*cmd,ok=True):
    r=sp.run(cmd,capture_output=True,timeout=30)
    if (r.returncode==0)!=ok or r.returncode<0 or b'Traceback' in r.stderr:
        raise RuntimeError(cmd,r.returncode,r.stderr[:500])
    return r
with tempfile.TemporaryDirectory() as folder:
    d=P(folder);src=d/'example.namak';out=d/'native';namak=[sys.executable,'namak.py']
    os.environ['NAMAK_CACHE']=str(d/'cache')
    compile_cmd=[*namak,'build',src,'--cc','gcc','--link','dynamic','-o',out]
    def dual(code,want=None):
        src.write_text(code)
        run(*compile_cmd)
        for cmd in ([*namak,'run',src],[out]):
            r=run(*cmd,ok=want is not None)
            if want is not None: assert r.stdout==want,(code,r.stdout)
    dual(P('examples/features18.namak').read_text(),b'OK 7.50\n')
    dual('fn main(){let a=farray(0,0.0);print(len(a));drop(a);let b=bytebuf(0,0);write_bytes(b);drop(b);}',b'0\n')
    dual('fn main(){let a=farray(100,0.25);a[99]=0.5;print_real(a[99],1);drop(a);}',b'0.5\n')
    dual('fn main(){let a=bytebuf(3,255);a[1]=0;write_bytes(a);drop(a);}',bytes([255,0,255]))
    dual('fn main(){let b=textview("ABCD");print(load16le(b,1));print(load24le(b,1));}',b'17218\n4473666\n')
    dual('fn f(a:farray,n:u64)->f64{var s=a[n];if n>0{s=s+f(a,n-1);}return s;}fn main(){let a=farray(3,2.5);print_real(f(a,2),2);}',b'7.50\n')
    dual('fn main(){let a=pair(1,2);let m=mark();for i in 0..4097{let p=pair(i,0);}rewind(m);print(second(a));}',b'2\n')
    for body in ['let a=farray(0,0.0);print(a[0]);','let a=farray(2,0.0);a[2]=1.0;','let a=bytebuf(1,256);','let a=bytebuf(1,1);a[0]=256;','let a=bytebuf(2,1);print(a[2]);','print(load24le(textview("AB"),0));','print(load16le(textview("AB"),1));','let p=pair(0,0);rewind(0);let q=pair(0,1);print(first(p));','print(1.0/0.0);']:
        dual('fn main(){'+body+'}')
    run(*compile_cmd,'--fp','ieee')
    assert b'inf' in run(out).stdout.lower()
    for body in ['let a=farray(1,0);','let b=bytebuf(1,0);b[0]=1.0;','let b=bytebuf(1,0);drop(b);print(b[0]);','let a=farray(1,0.0);let b=a;drop(a);']:
        src.write_text('fn main(){'+body+'}')
        run(*namak,'check',src,ok=False)
    print('Arrays, endian loads, pair generations, floating modes and type errors passed')
    code="""fn a(n:u64)->u64 {var x=1;for i in 0..n {x=x*3+i;}return x;}
fn b(n:u64)->u64 {var x=2;for i in 0..n {x=x*7+i*i;}return x;}
fn main(){print(a(10)+b(10));}"""
    for initial,expected in [(2,b'reused=0 rebuilt=3'),(3,b'reused=2 rebuilt=1'),(3,b'cache hit')]:
        src.write_text(code.replace('x=2;',f'x={initial};'))
        result=run(*compile_cmd,'--incremental','--cache-objects')
        assert expected in result.stderr,result.stderr
        assert run(out).stdout==run(*namak,'run',src).stdout
        print(result.stderr.decode().strip())
    src.write_text('fn handle(b:bytes)->u64{return count(b,x=>x==0);} fn main(){async_http(handle,0,4);}')
    run(*compile_cmd)
    with sp.Popen([out],stdout=sp.PIPE) as proc:
        try:
            port=int(proc.stdout.readline())
            for size,n in [(4096,4096),(4097,0),(90,1048576),(90,1)]:
                h=b'POST /count HTTP/1.1\r\nHost: a\r\nContent-Length: '+str(n).encode()+b'\r\nX: '
                h+=b'a'*(size-len(h)-4)+b'\r\n\r\n'
                with socket.create_connection(('127.0.0.1',port),timeout=5) as s:
                    s.sendall(h+b'\0'*n)
                    res=s.makefile('rb').read()
                    if size>4096:assert b'400 Bad Request' in res
                    else:assert json.loads(res.split(b'\r\n\r\n')[1])['result']==n
            assert proc.wait(timeout=5)==0
        finally:
            if proc.poll() is None:proc.kill()
    print('HTTP header boundary, complete buffer and maximum body checks passed')
