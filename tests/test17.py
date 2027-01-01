"""Release checks, run with Python 3.11+ on Linux x86-64-v3 or better."""
from pathlib import Path as P
import sys,subprocess as sp,os,tempfile,random,statistics as st,time,socket,json
root=P(__file__).resolve().parents[1]
os.chdir(root)
tests=0
def test(ok):
 global tests
 if not ok:raise AssertionError(tests)
 tests+=1
def call(*args,good=True):
 r=sp.run(list(map(str,args)),capture_output=True,timeout=30)
 if (r.returncode==0)!=good:raise ValueError((args,r.returncode,r.stderr[:500]))
 return r
with tempfile.TemporaryDirectory() as t:
 d=P(t);src=d/'test.namak';out=d/'test';payload=d/'data'
 namak=[sys.executable,'namak.py']
 os.environ['NAMAK_CACHE']=str(d/'cache')
 def dual(program,want=None):
  src.write_text(program)
  call(*namak,'build',src,'--cc','gcc','--link','dynamic','-o',out)
  for c in [[*namak,'run',src],[out]]:
   r=call(*c,good=want is not None)
   test(r.stdout==want if want is not None else b'error' in r.stderr.lower() or b'.namak:' in r.stderr)
 dual(P('examples/features17.namak').read_text(),b'Version 0.17\n5.00\n')
 dual('fn main(){let a=pair(1,2);rewind(0);let b=pair(9,7);print(first(a));}')
 dual('fn main(){let q=span(textview("AB"),1,18446744073709551615);print(len(q));}')
 dual('fn main(){write_bytes(array(1,256));}')
 dual('fn main(){print_real(sqrt64(-1.0),2);}')
 dual('fn main(){print_real(real64(bits64(3.25)),3);}',b'3.250\n')
 dual('fn main(){print(real64(9218868437227405312));}')
 dual('fn main(){if 2*4==8 {print(18446744073709551615+1);} else {print(1/0);}}',b'0\n')
 dual('fn add(n:u64)->u64 {var k=0;if n>0 {k=n+add(n-1);}return k;}fn main(){print(add(10));}',b'55\n')
 dual('fn span(n:u64)->u64{return n+1;} fn main(){let first=3;print(span(first));}',b'4\n')
 eq='fn same(a:bytes,i:u64,b:bytes,j:u64,n:u64)->bool{var k=0;while k<n && a[i+k]==b[j+k]{k=k+1;}return k==n;}'
 dual(eq+'fn main(){let x=textview("abc");print(same(x,0,x,0,3));print(same(x,0,x,1,9));}',b'true\nfalse\n')
 dual(eq+'fn main(){let x=textview("abc");print(same(x,0,x,0,4));}')
 src.write_text('fn main(){print(numbrr(0));}')
 msg=call(*namak,'check',src,good=False).stderr
 test(b'did you mean number?' in msg and b'^' in msg)
 src.write_text('fn main(){print(4*7);}')
 args=[*namak,'build',src,'--cc','gcc','--link','dynamic','--incremental','-o',out]
 test(b'cache hit' not in call(*args).stderr)
 test(b'cache hit' in call(*args).stderr)
 test(call(out).stdout==b'28\n')
 src.write_text('fn main(){print(4*8);}')
 test(b'cache hit' not in call(*args).stderr)
 test(call(out).stdout==b'32\n')
 src.write_text('fn main(){let d=read(0);print(count(d,x => x>=11 && x<=192));print(count(d,x => x<=22 || (x>=200 && x<250)));var s=0;for x in d {s=s+x*x+x+1;}print(s);}')
 c=d/'unit.c';c.write_bytes(call(*namak,'emit',src).stdout)
 call('gcc','-std=c11','-march=x86-64-v3','-O3','-pthread',c,'-o',out)
 rng=random.Random(17)
 for n in [0,1,15,16,17,31,32,33,63,64,65,4095,4096,4097,262143,262144,262145,16777217,33554439]:
  data=rng.randbytes(n) if n<1000000 else (bytes(range(256))*(n//256+1))[:n]
  payload.write_bytes(data)
  counts=[data.count(bytes([x])) for x in range(256)]
  want=('%d\n%d\n%d\n'%(sum(counts[11:193]),sum(counts[:23]+counts[200:250]),sum((x*x+x+1)*k for x,k in enumerate(counts)))).encode()
  for threads in [1,4]:
   os.environ['NAMAK_THREADS']=str(threads)
   test(call(out,payload).stdout==want)
 # HTTP body coalesced with headers, fragmented, NUL and invalid length.
 src.write_text('fn handle(b:bytes)->u64{return count(b,x=>x==0);} fn main(){async_http(handle,0,5);}')
 call(*namak,'build',src,'--cc','gcc','--link','dynamic','-o',out)
 with sp.Popen([out],stdout=sp.PIPE) as proc:
  try:
   port=int(proc.stdout.readline())
   for data in [b'',b'abc\0',b'\0'*5000,b'\0'*300000,None]:
    with socket.create_connection(('127.0.0.1',port),timeout=4) as sock:
     header=b'POST /count HTTP/1.1\r\nHost: localhost\r\nContent-Length: '+(str(len(data)).encode() if data is not None else b'foo')+b'\r\n\r\n'
     if data and len(data)>4096:
      sock.sendall(header[:10]);time.sleep(.003);sock.sendall(header[10:]+data)
     else:sock.sendall(header+(data or b''))
     resp=b''
     while packet:=sock.recv(2048):resp+=packet
     head,body=resp.split(b'\r\n\r\n',1)
     test(b'400' in head if data is None else json.loads(body)['result']==data.count(0))
   test(proc.wait(timeout=3)==0)
  finally:
   if proc.poll() is None:proc.kill()
print(tests,'release checks passed')
