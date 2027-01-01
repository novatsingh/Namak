"""Linux 0.19 regression tests. Each workload is built with all four modes."""
from pathlib import Path as P
import subprocess as sp,sys,os,random,tempfile,json,hashlib
os.chdir(P(__file__).resolve().parents[1])
rng=random.Random(1919)
calls=0
def call(args,ok=True):
    global calls
    r=sp.run(args,capture_output=True,timeout=55)
    if (r.returncode==0)!=ok or r.returncode<0 or b'Traceback' in r.stderr:
        raise RuntimeError(args,r.returncode,r.stderr[:600])
    calls+=1
    return r
with tempfile.TemporaryDirectory() as folder:
    d=P(folder)
    os.environ['NAMAK_CACHE']=str(d/'objects')
    src=d/'test.namak'
    namak=[sys.executable,'namak.py']
    modes=['release','safe','turbo','tiny']
    def build(mode,extra=()):
        p=d/mode
        cmd=[*namak,'build',src,'--'+mode,'--cpu','portable','--cc','gcc','--link','dynamic','--show-plan','-o',p,*extra]
        msg=call(cmd).stderr.decode()
        plan=json.loads(msg.splitlines()[0])
        assert plan['mode']==mode and plan['fp']==('ieee' if mode=='turbo' else 'checked')
        return p,msg
    scenarios=0
    for op in ['+','-','*']:
        for dst in ['a','c']:
            src.write_text('''fn main(){
let n=number(0);
let a=farray(n,1.25);
let b=farray(n,2.5);
let c=farray(n,0.0);
for i in 0..n {a[i]=float(i)+1.25;}
for i in 0..len(DST){DST[i]=a[i] OP b[i];}
var v=0.0;
for item in DST {v=v+item;}
print_real(v,3);
}'''.replace('DST',dst).replace('OP',op))
            bins=[build(m) for m in modes]
            assert 'pointwise_f64' in bins[0][1] and 'pointwise_f64' not in bins[1][1]
            for n in [0,1,3,4,5,7,8,9,127,128,129,262147]+[rng.randrange(2,4097) for _ in range(8)]:
                if n<4097:expected=call([*namak,'run',src,str(n)]).stdout
                else:
                    total=n*(n-1)/2+n*1.25
                    expected=('%.3f\n'%({'+':total+2.5*n,'-':total-2.5*n,'*':total*2.5}[op])).encode()
                for b,msg in bins:
                    os.environ['NAMAK_THREADS']='4' if n>4096 else '1'
                    assert call([b,str(n)]).stdout==expected
                scenarios+=1
    print(scenarios,'array inputs matched in all four modes',flush=True)
    for body in ['let a=farray(7,1.0);let b=farray(6,1.0);for i in 0..len(a){a[i]=a[i]+b[i];}',
                 'let a=bytebuf(4,257);print(a[2]);',
                 'let a=farray(4,2.0);for i in 0..5 {print(a[i]);}',
                 'let p=pair(0,0);rewind(0);let q=pair(1,2);print(first(p));']:
        src.write_text('fn main(){'+body+'}')
        for m in modes:call([build(m)[0]],ok=False)
    src.write_text('fn main(){let a=farray(4,1.0);let b=farray(4,1.0);for i in 0..len(a){a[i]=a[i]+b[i];}print_real(a[0],1);}')
    call([*namak,'build',src,'--safe','--turbo'],False)
    call([*namak,'build',src,'--safe','--fp','ieee'],False)
    call([*namak,'build',src,'--release','--cc','gcc','--link','dynamic'])
    assert call([src.with_suffix('')]).stdout==b'2.0\n'
    src.write_text('fn main(){let a=farray(4,real64(9218868437227405311));for i in 0..len(a){a[i]=a[i]+a[i];}print(a[0]);}')
    for m in modes:
        r=call([build(m)[0]],ok=m=='turbo')
        if m=='turbo':assert b'inf' in r.stdout.lower()
    src.write_text('fn main(){let a=bytebuf(4,1);let b=farray(4,2.0);for i in 0..4 {b[i]=b[i]+float(a[i]);}print_real(b[0],1);drop(b);drop(a);}')
    b,msg=build('release')
    assert 'proven read index' in msg and 'proven write index' in msg and call([b]).stdout==b'3.0\n'
    src.write_text('fn main(){let n=number(0);var x=1;for i in 0..n{x=x*3+i;}print(x);}')
    p,_=build('release',['--train-arg','25'])
    assert call([p,'42']).stdout==call([*namak,'run',src,'42']).stdout
    for mode in modes:
        p,msg=build(mode,['--incremental'])
        assert 'cache hit' not in msg
        p,msg=build(mode,['--incremental'])
        assert 'cache hit' in msg
    print('Bounds, checked arithmetic, incompatible switches, mode isolation, stack arrays, PGO and caching passed')
    print(calls,'process checks passed')
