"""Run with python tests.py. Add --native on the target CPU for SIMD coverage."""
import subprocess as sp, sys, tempfile, random, contextlib, io, os, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import namak
p=argparse.ArgumentParser()
p.add_argument('--native',action='store_true')
p.add_argument('--cc',default='gcc')
opts=p.parse_args()
cpu='native' if opts.native else 'portable'
os.chdir(Path(__file__).resolve().parents[1])
checks=0
def check(x,details):
    global checks
    if not x:raise AssertionError(details)
    checks+=1

bad=['','fn main(){let x = 1;} fn main(){}','fn main(){print(y);}',
     'fn main(){var n=1;n=true;}','fn main(){let x=1;x=2;}',
     'fn main(){if 1 {}}','fn main(){print(0x10000000000000000);}',
     'fn main(){print(read(0));}','fn main(){print(1+false);}',
     'fn main(){print(count(1,x => x >= 8));}','fn main(){let t=1;let t=2;}',
     'fn main(){for i in 1..3{} print(i);}','fn main(){let n=read(true);}',
     'fn main(){print(true == 1);}','fn main(){print(2)}','fn main(){print("oops);}',
     'fn main(){let x=1;for x in 0..3{}}','fn f()->u64 { return true; } fn main(){}',
     'fn main(){print(unknown(1));}','fn main() { for k in 0..4 { k=1; } }']
for src in bad:
    try:namak.Parser(src).parse()
    except namak.Error:check(True,src)
    else:raise AssertionError(src)
def compare(src,tests,folder):
    f=folder/'test.namak'
    f.write_text(src)
    funcs=namak.Parser(src).parse()
    bins=[]
    for opt in [True,False]:
        exe=folder/('test'+str(int(opt))+('.exe' if os.name=='nt' else ''))
        sp.run([sys.executable,'namak.py','build',str(f),'-o',str(exe),'--cc',opts.cc,'--cpu',cpu]+([] if opt else ['--plain']),check=True)
        bins.append(exe)
    for data,extra,ans in tests:
        arg=folder/'sample.bin'
        arg.write_bytes(data)
        argv=[str(arg),*extra]
        capture=io.StringIO()
        try:
            with contextlib.redirect_stdout(capture):namak.Interpreter(funcs,argv).run()
            result=capture.getvalue()
        except (namak.Error,OSError):result=None
        check(result==ans,('interpreter',src,result,ans))
        for exe in bins:
            r=sp.run([str(exe),*argv],capture_output=True,text=True,timeout=10)
            check((r.returncode==1 and 'error:' in r.stderr) if ans is None else r.returncode==0 and r.stdout==ans,(exe,src,r,ans))
def example(name):return Path('examples',name+'.namak').read_text()
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    rng=random.Random(1515)
    compare(example('hello'),[(b'',[],'Hello from Namak!\n6765\n')],d)
    compare(example('primes').replace('number(0)','number(1)'),[(b'',[str(n)],f'{a}\n') for n,a in [(0,0),(2,0),(3,1),(100,25),(10000,1229)]],d)
    cases=[(b'',[],None),(b'\x02\xff',[],None)]
    for n in [0,1,3,31,32,33,63,64,65,127,128,255,256,257,4095,4096,4097,8201]:
        data=rng.randbytes(n)
        for q in [0,1,4,7,23,24,27,64]:
            cuts=([0,1,127,128,255,255]+list(rng.randbytes(q)))[:q]
            out=''.join(str(sum(v>=c for v in data))+'\n' for c in cuts)
            cases.append((bytes([q,*cuts])+data,[],out))
    compare(example('report'),cases,d)
    pixels=[b'',b'\xff',bytes(range(256)),rng.randbytes(8999)]
    compare(example('contrast'),[(v,[],str(sum(x>=101 for x in v))+'\n') for v in pixels],d)
    compare(example('stats'),[(b'\x00\x80\xff',[str(n)],'3\n383\n'+str(sum(x>=n for x in [0,128,255]))+'\n') for n in [0,128,255,256,2**64-1]]+[(b'',[k],None) for k in ['-1','abc','18446744073709551616','']],d)
    compare('''fn main(){
      let a=read(0);
      print(count(a,x=>x>=64 && x<192));
      print(count(a,y=>y%2==0));
      print(count(a,x=>x<0));
      print(count(a,z=>z>=0));
      print(count(a,w=>w>=w));
      print(count(a,m=>m==0 || 6/m>0));
    }''',[(bytes(range(256)),[],'128\n128\n0\n256\n256\n7\n'),(b'',[],'0\n'*6)],d)
    compare('''fn main(){
      let n=number(1);
      print(0-1);
      print(0xffffffffffffffff + 1);
      print(2 + 3 * 4);
      print((5 | 2) ^ (7 & 3));
      if true {print("yes");} else {print("no");}
      print(false && 1/n>1);
      print(true || 1/n>1);
      print(!false);
    }''',[(b'',['0'],'18446744073709551615\n0\n14\n4\nyes\nfalse\ntrue\ntrue\n')],d)
    compare('''fn main(){ let d=read(0); print(count(d,x=>10/x>2)); }''',
            [(b'',[],'0\n'),(bytes([1,2,3,4]),[],'3\n'),(b'\0',[],None)],d)
    compare('''fn main(){ let d=read(0); let n=number(1); print(slice(d,1,n)[0]); }''',
            [(b'12',['2'],'50\n'),(b'',['0'],None),(b'12',['1'],None),(b'12',['3'],None)],d)
    compare('''fn main(){ var n=4; for i in 0..n { n=0; print(i); } }''',[(b'',[],'0\n1\n2\n3\n')],d)
    compare(example('summary'),[(b'',[],'Daily average\n4\n11.25\n')],d)
    compare(example('energy'),[(b'header\nA;B;1.222;x\nC;D;?;z\nE;F;2.333;x',[],'2\n1\n3555\n2333\n'),(b'header',[],'0\n0\n0\n0\n'),(b'header\nx;',[],'0\n0\n0\n0\n')],d)
    compare('''struct Stats { name: str, value: f64, found: bool }
fn item(n: u64) -> Stats {return Stats("Δ", -2.5 * float(n) + 0.5, true);}
fn main() {
    let result = item(3);
    print(result.name);
    print(result.value);
    print(result.found);
    print(len(result.name));
    print(2.5 / 0.5);
    print(!starts_with("abc","abcd"));
    print("abc" == "abc");
    print("abc" != "xyz");
    print(2.5 < 7.0);
    print(1.0 - 3.0);
}''',[(b'',[],'Δ\n-7\ntrue\n2\n5\ntrue\ntrue\ntrue\ntrue\n-2\n')],d)
    compare('''fn main(){ let a=array(number(1),2); a[number(2)]=9;
        var total=0; for x in a { total=total+x; } print(total); print(a[0]);}''',
        [(b'',['5','3'],'17\n2\n'),(b'',['0','0'],None),(b'',['1','1'],None),(b'',['33554433','0'],None)],d)
    compare('''fn main(){ for j in 1..4 { let a=array(j,1); let alias=a;
        alias[0]=j; print(a[0]); print(a[j-1]); } }''',[(b'',[],'1\n1\n2\n1\n3\n1\n')],d)
    compare('fn main(){print(1.0 / 0.0);}',[(b'',[],None)],d)
    compare('''fn main(){let d=read(0);let n=len(d);var i=0;
        while i<n && d[i]!=46 { i=i+1; } print(i);}''',
        [(x,[],str(x.index(46) if 46 in x else len(x))+'\n') for x in [b'',b'.',b'abc.def',b'abcdef'] ],d)
    compare('''fn main(){let d=read(0);let n=len(d);var i=0;
        while i<n && d[i]!=46 { i=i+2; } print(i);}''',[(b'a.b.',[],'4\n')],d)
    compare('''fn main(){let a=read(0);let b=slice(a,0,len(a));
        for t in b {print(count(a,x=>x>=t));}}''',[(bytes(257),[],'257\n'*257)],d)
    for invalid in ['fn main(){print(1.0+2);}', 'fn main(){let x=array(2,0);x[0]="x";}',
        'fn main(){print(1.0%2.0);}', 'fn main(){print("a"<"b");}', 'fn main(){let a=read(0);a[0]=1;}',
        'struct X { x: u64, x: str } fn main(){}','struct X { a: str } fn main(){print(X("a").b);}',
        'fn main(){print(-1);}', 'fn main(){var b=array(1,2);}', 'fn main(){print(float("1"));}']:
        try:namak.Parser(invalid).parse()
        except namak.Error:check(True,invalid)
        else:raise AssertionError(invalid)
    # Large reductions and short tails. The independent answer uses a frequency table.
    from collections import Counter
    exe=d/('batch.exe' if os.name=='nt' else 'batch')
    sp.run([sys.executable,'namak.py','build','examples/report.namak','--cpu',cpu,'--cc',opts.cc,'-o',str(exe)],check=True)
    for n,q in [(2**21-1,27),(2**21,28),(2**22+3,40),(2**22+63,64),(2**22+1,255)]:
        seq=rng.randbytes(n)
        h=Counter(seq)
        cuts=rng.randbytes(q)
        expected=''.join(str(sum(v for x,v in h.items() if x>=t))+'\n' for t in cuts)
        inp=d/'large'
        inp.write_bytes(bytes([q])+cuts+seq)
        for t in ['1','2','3','4']:
            got=sp.check_output([str(exe),str(inp)],env=dict(os.environ,NAMAK_THREADS=t),text=True)
            check(got==expected,(n,q,t))
    compare(namak.sources(Path('examples/meter.namak')), [
        (b'h\r\na;b;3.501\r\na;b;0.005\na;b;?\n',[],'2\n1\n3506\n3501\n'),
        (b'h\na;b;0.002',[],'1\n0\n2\n2\n'),(b'h',[],'0\n0\n0\n0\n'),
        (b'h\na;b;18446744073709551.616',[],None),
        (b'h\na;b;7.12',[],None),(b'h\na;b;3.x01',[],None),
        (b'h\na;b',[],None),(b'h\na;b;\n',[],'0\n1\n0\n0\n')],d)
    compare(example('classes'),[(bytes(range(256)),[],'52\n'),(b'',[],'0\n'),(b'919Az',[],'2\n')],d)
    compare(example('moments'),[(b'\x00\xff\x01',[],'65026\n'),(b'',[],'0\n')],d)
    compare('''fn main(){var n=4;let x=3;for i in 0..n { n=n+i*x; } print(n);
        for j in 7..3 {n=n+1;}print(n);
        for j in 0..2 {n=n+n;}print(n);}''',[(b'',[],'22\n22\n88\n')],d)
    compare('''fn main(){let a=array(4,0);for i in 0..4{a[i]=i%256;}
        print(len(a));print(a[2]);var x=0;for j in a{x=x+j;}print(x);
        let b=array(3,0);let alias=b;alias[1]=500;print(b[1]);}''',[(b'',[],'4\n2\n6\n500\n')],d)
    compare('fn main(){let a=array(1,0);a[1]=10;}',[(b'',[],None)],d)
    compare('fn main(){let a=array(2,0);a[0]=256;print(a[0]);}',[(b'',[],'256\n')],d)
    compare('fn main(){let a=array(0,5);print(len(a));}',[(b'',[],'0\n')],d)
    src=d/'root.namak';src.write_text('import util;\nfn main(){print(value());}')
    pkg=d/'util.namak';pkg.write_text('fn value()->u64{return 42;}')
    namak.sources(src,'lock')
    check('42' in namak.sources(src),'locked module')
    pkg.write_text('fn value()->u64{return 23;}')
    try:namak.sources(src)
    except namak.Error:check(True,'changed module')
    else:raise AssertionError('stale lock')
    pkg.write_text('import root;')
    try:namak.sources(src)
    except namak.Error:check(True,'cycle')
    else:raise AssertionError('cycle not caught')
    for app,expected in [('layout','byte-wide'),('moments','domain_sum'),('classes','noncontiguous')]:
        e=namak.Emitter(namak.Parser(example(app)).parse());e.render()
        check(expected in ' '.join(e.notes),app)
print(f'{checks} checks passed · {opts.cc} · {cpu}')
