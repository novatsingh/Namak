"""Test application and compiler controls with interleaved, verified executions."""
import sys,os,subprocess as sp,csv,hashlib,tempfile,random
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'native34'))
from corpus import make

b,out=map(lambda p:Path(p).resolve(),sys.argv[1:3])
cpu,group=sys.argv[3:5]
rng=random.Random(371)
with tempfile.TemporaryDirectory() as work,out.open('x') as fp:
    t=Path(work)
    log=t/'sample.txt'
    make(log)
    assert hashlib.sha256(log.read_bytes()).hexdigest()=='5cd8bb327d8124c941add4ff761722957628528ea7ac02b142b62b2ff62663a4'
    dest=t/'output'
    wr=csv.writer(fp,lineterminator='\n')
    wr.writerow('pattern version mode cpus round elapsed_s cpu_s peak_kib'.split())
    def run(k,tests,expected,reps):
        for r in range(reps+1):
            for v,mode,aff,cmd in rng.sample(tests,len(tests)):
                dest.unlink(missing_ok=True)
                sample=sp.check_output(['taskset','-c',aff,b/'timer',dest,*cmd],
                        env=dict(os.environ,NAMAK_THREADS='4' if aff==group else '1',LC_ALL='C'),text=True).split()
                assert sorted(dest.read_bytes().splitlines())==expected,(v,k,mode)
                if r:wr.writerow([k,v,mode,aff,r,*sample])
        fp.flush()
    for k in ['ERROR','NEEDLE_A','INFO','level=INFO','host=node-001']:
        tests=[]
        for v in ('34','37'):
            for mode,aff in [('mapped',cpu),('parallel',group)]:
                tests.append((v,mode,aff,[b/('namaksearch'+v),'-c',k,log]))
        tests.append(('37','stream',cpu,[b/'namaksearch37','--stream','-c',k,log]))
        if k=='ERROR':
            for v in ['35','36','37']:
                tests.append((v,'control',cpu,[b/('namaksearch'+v+('-control' if v=='37' else '')),'-c',k,log]))
        with log.open('rb') as source:count=sum(k.encode() in line for line in source)
        run(k,tests,[str(count).encode()],15)
    tree=t/'tree'
    matches=[]
    for i in range(10000):
        p=tree/f'd{i//100:02}'/f'file_{i%100:03}.txt'
        p.parent.mkdir(exist_ok=True,parents=True)
        if i%37==0:
            p.write_text(f'alpha beta gamma\nNEEDLE_A file {i}\n')
            matches.append(str(p).encode()+b':1')
        else:p.write_text(f'alpha beta gamma delta {i}\n')
    run('tree',[(v,'tree',cpu,[b/('namaksearch'+v),'-r','-c','NEEDLE_A',tree])
                for v in ('34','37')],sorted(matches),7)
    print('All search outputs verified.')
