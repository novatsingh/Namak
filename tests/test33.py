from test32 import both, root, Path, tempfile
with tempfile.TemporaryDirectory() as d:
    tmp=Path(d)
    both(tmp,(root/'examples/numbers33.namak').read_text(),flags=['--strict'],
         expected=b'11\n3\n-4\n2.5\n1\n-1\n42\n1\n')
    both(tmp,'''fn main(){
      print(u8(255)+u8(1)); print(i64(0x7fffffffffffffff)+i64(1));
      print(-i32(7)%i32(3)); print(rotl(u16(0x8000),0)); print(rotr(u8(1),1));
      print(f32(16777216.0)+f32(1.0)); print(i16(65535)<i16(0));
    }''',expected=b'0\n-9223372036854775808\n-1\n32768\n128\n16777216\ntrue\n')
    for expr in ('u8(255)+u8(1)','shl(u16(1),16)','i64(1)/i64(0)','-i8(128)'):
        both(tmp,'fn main(){print('+expr+');}',flags=['--strict'],status=1)
print('0.33 scalar and layout checks passed')
