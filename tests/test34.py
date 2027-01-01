from test32 import both, root, Path, tempfile, sp, cli
with tempfile.TemporaryDirectory() as d:
    t=Path(d)
    both(t,'''packed struct Row { lo:i16, hi:u8, temp:f32 }
        fn main(){json(Row(-i16(2),u8(3),f32(1.75)));}''',
        expected=b'{"lo":-2,"hi":3,"temp":1.75}\n')
    sample=(root/'examples/parallel34.namak').read_text()
    both(t,sample,flags=['--strict'],expected=b'488\n5\n')
    both(t,'''fn work(d:bytes,k:bytes,c:u64,i:u64,n:u64)->u64{
          let seen=atomic_add(63,1); return i;
        }
        fn main(){
          let d=textview("");
          for pass in 0..8 {
            print(parallel_sum(d,d,0,1003,4,work));
          }
          print(atomic_load(63)); print(parallel_sum(d,d,0,0,1,work));
        }''',expected=b'502503\n'*8+b'8024\n0\n')
    both(t,sample.replace('len(d),4','len(d),65'),status=1)
    for body in ('print(i);','let f=read(0);','let scratch=array(3,0);','let f=file_open(data);'):
        bad=t/'bad.namak'
        bad.write_text(sample.replace('let tick=atomic_add(0,1);',body))
        result=sp.run([*cli,'check',bad],capture_output=True)
        assert result.returncode==1 and b'worker cannot' in result.stderr,result
print('0.34 concurrency checks passed')
