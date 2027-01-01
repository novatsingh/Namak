"""Reproduce the Linux comparison. The timer waits for a native executable, never links to one."""
import csv, hashlib, os, random, shutil, subprocess as sp, sys, tempfile, zipfile
from pathlib import Path
from corpus import make

here=Path(__file__).resolve().parent
binaries,corpus,result=map(lambda p:Path(p).resolve(),sys.argv[1:4])
cpu=sys.argv[4] if len(sys.argv)>4 else '4'
group=sys.argv[5] if len(sys.argv)>5 else '4-7'
rng=random.Random(340)
files={p:h for h,p in (x.split() for x in (here/'corpus.sha256').read_text().splitlines())}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for p,h in files.items():assert sha(corpus/p)==h
def measure(output,cmd,cpus=cpu):
    output.unlink(missing_ok=True)
    w,c,m=sp.check_output(['taskset','-c',cpus,binaries/'timer',output,*cmd],
                         env=dict(os.environ,LC_ALL='C',NAMAK_THREADS='4'),text=True).split()
    return w,c,m

with tempfile.TemporaryDirectory() as tmp, result.open('x') as out:
    t=Path(tmp)
    wr=csv.writer(out,lineterminator='\n')
    wr.writerow('workload file version round cpus bytes result_bytes elapsed_s cpu_s peak_kib'.split())
    def record(test,p,v,r,affinity,size,got,stats):
        if r:
            wr.writerow([test,p,v,r,affinity,size,got,*stats])
            out.flush()
    def order(versions):
        values=list(versions)
        rng.shuffle(values)
        return values
    arc=t/'a.zip'
    raw=t/'raw'
    for mode in ('0','1'):
        for p in order(files):
            src=corpus/p
            size=src.stat().st_size
            print(mode,p,flush=True)
            for r in range(4):
                for v in order(['31','34']):
                    tool=binaries/('namakzip'+v)
                    c=measure(arc,[tool,src,mode])
                    x=measure(raw,[tool,arc,'9'])
                    assert sha(raw)==files[p]
                    if not r:
                        with zipfile.ZipFile(arc) as z:
                            assert hashlib.sha256(z.read('data.bin')).hexdigest()==files[p]
                    for op,stats in [('compress',c),('extract',x)]:
                        record(op+mode,p,v,r,cpu,size,arc.stat().st_size,stats)
    # Identical 0.2 application sources built with each distinct compiler.
    for r in range(6):
        for v in order(['31','32','33','34']):
            src=corpus/'xml'
            tool=binaries/('namakzip'+v+('-old' if v!='31' else ''))
            c=measure(arc,[tool,src,'1'])
            x=measure(raw,[tool,arc,'9'])
            assert sha(raw)==files['xml']
            for op,stats in [('compile_control_c',c),('compile_control_x',x)]:
                record(op,'xml',v,r,cpu,src.stat().st_size,arc.stat().st_size,stats)
    log=t/'log.txt'
    make(log)
    assert sha(log)=='5cd8bb327d8124c941add4ff761722957628528ea7ac02b142b62b2ff62663a4'
    query=t/'q'
    old=t/'old'
    (old/'bin').mkdir(parents=True)
    (old/'bin/namaksearch').symlink_to(binaries/'namaksearch31')
    shutil.copy(here/'baseline/launcher.sh',old/'namaksearch')
    (old/'namaksearch').chmod(0o755)
    new=binaries/'namaksearch34'
    for item in ['ERROR','NEEDLE_A','INFO']:
        query.write_text(item)
        expected=str(sum(item.encode() in line for line in log.open('rb'))).encode()+b'\n'
        tests=[('native',v,cpu,[binaries/('namaksearch'+v+('-old' if v!='31' else '')),query,'1',log])
               for v in ['31','32','33','34']]
        tests.extend([('rebuild','34',cpu,[new,query,'1',log]),('parallel','34',group,[new,query,'1',log]),
                      ('cli','31',cpu,[old/'namaksearch','-c',item,log]),('cli','34',cpu,[new,'-c',item,log])])
        for r in range(12):
            for label,v,aff,cmd in order(tests):
                stats=measure(raw,cmd,aff)
                assert raw.read_bytes()==expected
                record(label,item,v,r,aff,log.stat().st_size,len(expected),stats)
    tree=t/'tree'
    expected=[]
    for i in range(10000):
        f=tree/f'd{i//100:02}'/f'file_{i%100:03}.txt'
        f.parent.mkdir(exist_ok=True,parents=True)
        if i%37==0:
            f.write_text(f'alpha beta gamma\nNEEDLE_A file {i}\n')
            expected.append((str(f)+':1').encode())
        else:f.write_text(f'alpha beta gamma delta {i}\n')
    size=sum(f.stat().st_size for f in tree.rglob('*.txt'))
    for r in range(6):
        for v,cmd in order([('31',old/'namaksearch'),('34',new)]):
            stats=measure(raw,[cmd,'-r','-c','NEEDLE_A',tree])
            assert sorted(raw.read_bytes().splitlines())==sorted(expected)
            record('tree','10000',v,r,cpu,size,raw.stat().st_size,stats)
    data=t/'data'
    chunk=bytes(range(256))*4096
    with data.open('wb') as f:
        for _ in range(128):f.write(chunk)
    for r in range(6):
        for v in order(['31','32','33','34']):
            cmd=[binaries/('window'+v),data]
            if v=='31':cmd.append('2048')
            stats=measure(raw,cmd)
            assert raw.read_bytes()==b'524288\n'
            record('lines','128MiB',v,r,cpu,data.stat().st_size,raw.stat().st_size,stats)
    data.unlink()
    with data.open('wb') as f:
        f.write((corpus/'xml').read_bytes()[:1048576])
        f.truncate(1<<30)
    for r in range(4):
        stats=measure(raw,[binaries/'window34',data])
        assert int(raw.read_bytes())==(corpus/'xml').read_bytes()[:1048576].count(b'\n')
        record('lines','1GiB_sparse','34',r,cpu,1<<30,raw.stat().st_size,stats)
print('All measurements verified.')
