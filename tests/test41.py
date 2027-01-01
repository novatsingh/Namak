"""Check decisions and output equivalence, including cases where fusion is illegal."""
import json
import os
from pathlib import Path
import random
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
cli = [sys.executable, root / 'namak.py']
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    src, inp, exe = d/'program.namak', d/'data', d/'program'

    def ir(body):
        src.write_text('fn main(){let data=read(0);' + body + '}')
        return [x['op'] for x in json.loads(sp.check_output([*cli, 'ir', src]))['regions']]

    def build(*args):
        sp.run([*cli, 'build', src, '--link', 'dynamic', *args, '-o', exe], check=True)

    rng = random.Random(41)
    for mode, first in (('reuse_count', 10), ('fused_byte_counts', 44)):
        body = f'let a=count(data, c=>{first}==c);let b=count(data, c=>c==10);print(a);print(b);'
        assert mode in ir(body)
        build('--strict', '--allow', 'read')
        for n in (0,1,15,16,31,32,33,63,64,65,127,128,129,1023,4097,8388673):
            raw = rng.randbytes(n).translate(bytes(b',\n\x00\xffA'[i%5] for i in range(256)))
            inp.write_bytes(raw)
            for cap in ('auto','scalar','avx2'):
                env = dict(os.environ, NAMAK_SIMD=cap, NAMAK_THREADS='4')
                got = sp.check_output([exe, inp], env=env)
                assert list(map(int, got.split())) == [raw.count(first), raw.count(10)]
        assert '#define NAMAK_PAIR_COUNTS' not in sp.check_output([*cli, 'emit', '--plain', src], text=True)
    for body in (
        'let other=read(1);print(count(data,x=>x==0));print(count(other,x=>x==1));',
        'print(count(data,x=>x==0));print(count(data,x=>x==number(1)));',
        'print(count(data,x=>x==0));print(count(data,x=>x==255+1));',
        'print(count(data,x=>x==0));print(1);print(count(data,x=>x==0));',
    ):
        assert not {'fused_byte_counts','reuse_count'}.intersection(ir(body))
    assert 'bounded_byte_load' in ir('let n=len(data);for i in 0..n {print(data[i]);}')
    assert 'bounded_byte_load' not in ir('for i in 0..len(data)+1 {print(data[i]);}')
    build()
    inp.write_bytes(b'xy')
    result = sp.run([exe,inp], capture_output=True)
    assert result.returncode and result.stdout==b'120\n121\n'
    assert 'bounded_byte_load' not in ir('var x=data;for i in 0..len(x){x=slice(data,0,0);print(x[i]);}')
    src.write_text('fn h(x:u64,y:u64)->u64{let k=x*1;return (k|0)+(y&0);}fn main(){print(h(number(0),number(1)));}')
    graph = json.loads(sp.check_output([*cli,'ir',src]))['regions']
    assert any(r['op']=='scalar_ssa' and len(r['live'])==1 for r in graph), graph
    build()
    assert sp.check_output([exe,'18446744073709551615','11']).strip()==b'18446744073709551615'
print('Count fusion, repeated reductions, guarded byte loads and scalar identities passed')
