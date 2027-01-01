from test32 import both, root, Path, tempfile, sp, cli
with tempfile.TemporaryDirectory() as d:
    tmp=Path(d)
    both(tmp,(root/'examples/generic36.namak').read_text(),flags=['--strict'],expected=b'255\n-11\n0.75\n')
    both(tmp,'''struct Point {x:u64}
        fn select[A,B](flag:bool,a:A,b:A,ignored:B)->A{
            var v=b; if flag {v=a;} return v;
        }
        fn main(){
            print(select[Point,bool](false,Point(0),Point(91),true).x);
            print(select[u8,u64](true,u8(8),u8(5),1));
            print(select[u8,u64](false,u8(8),u8(5),2));
            print("select[T](x)");
        }''',expected=b'91\n8\n5\nselect[T](x)\n')
    both(tmp,'fn inc[T](x:T)->T{return x+T(1);} fn main(){print(inc[u8](u8(255)));}',
         flags=['--strict'],status=1)
    for src,reason in [
        ('fn f[T](a:T)->T{return a;} fn main(){print(f[u8](7));}','expected u8'),
        ('fn f[T](a:T)->T{return a;} fn main(){print(f[M](7));}','unknown generic type'),
        ('fn f[T](a:T)->T{return a;} fn main(){print(f[u8,u8](7));}','argument count'),
        ('fn f[T,T](a:T)->T{return a;} fn main(){}','duplicate type'),
        ('fn f[T](a:T)->T{return f[T](a);} fn main(){print(f[u64](1));}','recursive generic'),
        ('fn f[T](a:T)->u64{return len(read(a));} fn main(){print(f[u64](0));}','--allow read')]:
        srcfile=tmp/'bad.namak'
        srcfile.write_text(src)
        r=sp.run([*cli,'check','--strict',srcfile],capture_output=True)
        assert r.returncode==1 and reason.encode() in r.stderr and b'Traceback' not in r.stderr,r
print('0.36 specialization, record types, permissions and rejection checks passed')
