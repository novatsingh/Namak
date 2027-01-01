"""Lookahead, overlapping expansion and immutable-source copies."""
from test32 import both, Path, tempfile, cli, sp
with tempfile.TemporaryDirectory() as d:
    t=Path(d)
    data=bytes([255,5,236,24,101])
    source=t/'data'
    source.write_bytes(data)
    expected=b''.join((str((int.from_bytes(data,'little')>>i)&((1<<n)-1))+'\n').encode()
                      for i in range(49) for n in range(25))
    both(t,'''fn main(){
        let d=read(0);
        for i in 0..49 { for n in 0..25 { print(peek_bits(d,i,n)); } }
    }''',[source],expected=expected,flags=['--strict','--allow','read'])
    both(t,'''fn main(){
        let out=bytebuf(20,0);
        let a=buf_copy(out,0,textview("abc"),0,3);
        let b=buf_repeat(out,3,3,14);
        let c=buf_repeat(out,17,1,3);
        let d=buf_copy(out,1,buf_view(out,0,20),0,8);
        write_bytes(out);
    }''',expected=b'aabcabcababcabcabbbb')
    for expr in ['buf_repeat(b,0,1,4)','buf_repeat(b,1,0,1)','buf_repeat(b,2,1,4)',
                 'peek_bits(textview("a"),0,25)','buf_copy(b,0,textview("x"),0,2)']:
        both(t,'fn main(){let b=bytebuf(4,0);print('+expr+');}',status=1)
    code=t/'bad.namak'
    code.write_text('fn main(){let b=bytebuf(10,1);for ch in b {let x=buf_repeat(b,1,1,5);}}')
    r=sp.run([*cli,'check','--strict',code],capture_output=True)
    assert r.returncode==1 and b'read-only' in r.stderr,r
print('0.37 bit offsets, tails, overlap and strict ownership passed')
