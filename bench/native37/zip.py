"""Compare default and turbo archives on the twelve pinned Silesia files."""
import csv,hashlib,os,random,subprocess as sp,sys,tempfile,zipfile
from pathlib import Path

here=Path(__file__).resolve().parent
binpath,corpus,out=map(lambda p:Path(p).resolve(),sys.argv[1:4])
cpu=sys.argv[4]
rng=random.Random(37)
expected={f:h for h,f in (line.split() for line in (here.parent/'native34/corpus.sha256').read_text().splitlines())}
def sha(path):
    with path.open('rb') as source:return hashlib.file_digest(source,'sha256').hexdigest()
def time_cmd(path,cmd):
    path.unlink(missing_ok=True)
    return sp.check_output(['taskset','-c',cpu,binpath/'timer',path,*cmd],
             text=True,env=dict(os.environ,NAMAK_THREADS='1',LC_ALL='C')).split()
with tempfile.TemporaryDirectory() as temp,out.open('x') as log:
    arc=Path(temp)/'out.zip'
    restored=Path(temp)/'raw'
    wr=csv.writer(log,lineterminator='\n')
    wr.writerow('mode file version round cpu input_bytes zip_bytes encode_s encode_cpu_s encode_kib decode_s decode_cpu_s decode_kib zip_sha256 restored_sha256'.split())
    for mode in ('0','1'):
        for f in rng.sample(list(expected),len(expected)):
            print(mode,f,flush=True)
            src=corpus/f
            assert sha(src)==expected[f]
            digest=None
            for r in range(4):
                for v in rng.sample(['34','37'],2):
                    app=binpath/('namakzip'+v)
                    c=time_cmd(arc,[app,src,mode])
                    x=time_cmd(restored,[app,arc,'9'])
                    got=sha(restored)
                    assert got==expected[f]
                    z=sha(arc)
                    if digest is None:digest=z
                    assert z==digest, (f,v,'archive differs')
                    if r==0:
                        with zipfile.ZipFile(arc) as check:
                            assert hashlib.sha256(check.read('data.bin')).hexdigest()==expected[f]
                    else:
                        wr.writerow([mode,f,v,r,cpu,src.stat().st_size,arc.stat().st_size,*c,*x,z,got])
                        log.flush()
print('192 restores and 48 independent decodes passed.')
