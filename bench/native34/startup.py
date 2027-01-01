"""Time a fresh native search process on a tiny input, including fork and exec."""
import csv, os, sys, subprocess as sp, tempfile, random
from pathlib import Path
b,out=map(lambda s:Path(s).resolve(),sys.argv[1:3])
cpu=sys.argv[3]
rng=random.Random(34)
with tempfile.TemporaryDirectory() as d,out.open('x') as f:
    t=Path(d)
    q=t/'query'
    q.write_bytes(b'ERROR')
    data=t/'tiny'
    data.write_bytes(b'OK\nERROR failed\n')
    result=t/'result'
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['version','round','elapsed_s','cpu_s','peak_kib'])
    for i in range(32):
        for v in rng.sample(['31','34'],2):
            result.unlink(missing_ok=True)
            args=[q,'1',data] if v=='31' else ['-c','ERROR',data]
            stats=sp.check_output(['taskset','-c',cpu,b/'timer',result,b/('namaksearch'+v),*args],
                                   env=dict(os.environ,NAMAK_THREADS='1'),text=True).split()
            assert result.read_bytes()==b'1\n'
            if i:writer.writerow([v,i,*stats])
