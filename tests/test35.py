"""Compare scalar reference, portable SIMD and host SIMD on unaligned spans."""
from test32 import both, root, Path, tempfile, sp, cli
import random
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    data=t/'data'
    data.write_bytes(bytes([255])*64+bytes(range(128))+random.Random(35).randbytes(80))
    src=t/'mask.namak'
    program='''fn main(){
        let d=read(0);
        for p in 0..len(d)+1 {
            let m=byte_mask(d,p,255);
            print(m); print(trailing_zeros(m)); print(popcount64(m));
            let n=min(128,len(d)-p);
            print(prefix_len(d,0,d,p,n));
            print(prefix_len(d,p,d,p,n));
            if n>=8 { print(load32le(d,p)); print(load64le(d,p)); }
        }
    }'''
    src.write_text(program)
    expected=sp.check_output([*cli,'run',src,data])
    assert expected.splitlines()[:3]==[b'18446744073709551615',b'0',b'64']
    code=sp.check_output([*cli,'emit','--release',src])
    for flags in (['-DNAMAK_SCALAR_BYTES'],[],['-march=native']):
        exe=t/'scan'
        sp.run(['gcc','-O3',*flags,'-x','c','-','-lm','-pthread','-o',exe],input=code,check=True)
        assert sp.check_output([exe,data])==expected
    for expr in ('load64le(d,1)','prefix_len(d,0,d,2,7)','byte_mask(d,0,256)'):
        both(t,'fn main(){let d=textview("12345678");print('+expr+');}',status=1)
print('0.35 unaligned scans, tails and bounds passed')
