"""Interleave compiler versions on identical CPU workloads, including process startup."""
import argparse
import os
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess as sp
import sys
import tempfile
import time

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('projects', nargs=3, type=Path, help='Paths to 0.28, 0.29, 0.30')
parser.add_argument('--rounds', type=int, default=24)
args = parser.parse_args()
if args.rounds < 5:
    parser.error('use five or more measured rounds')
if sys.platform != 'linux' or platform.machine() != 'x86_64':
    parser.error('the Rust mmap wrapper targets Linux x86-64')
os.environ['NAMAK_THREADS']='1'
projects = args.projects+[root]
versions = [(p/'VERSION').read_text().strip() for p in projects]
assert versions == ['0.28.0','0.29.0','0.30.0','0.31.0']
cases = [(versions[0],projects[0]),(versions[-1],root)]
cases += [(v+' strict',p) for v,p in zip(versions,projects)]
cases += [('Rust',None),('Rust checked',None)]
results = {}
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    data = d/'fixture'
    row = b'alpha beta 1234\n'
    count = 1<<22
    data.write_bytes(row*count)
    for example, argv, expected in [
            ('lines',[data],[count]),
            ('words',[data],[count,3*count,16*count]),
            ('primes',['200000'],[17984])]:
        timings, sections, sizes = {}, {}, {}
        for key,project in cases:
            exe = d/key
            if project is None:
                flags=['-C','overflow-checks=yes'] if 'checked' in key else []
                sp.run(['rustc','--edition=2021','-C','opt-level=3','-C','target-cpu=x86-64',
                        *flags,root/'bench/reference.rs','-o',exe],check=True)
            else:
                flags = ['--strict'] if 'strict' in key else []
                if flags and example!='primes':
                    flags.extend(['--allow','read'])
                sp.run([sys.executable,project/'namak.py','build',root/'examples'/(example+'.namak'),
                        '--release','--link','dynamic','--cc','gcc','--cpu','portable',*flags,'-o',exe],check=True)
            section=d/'section'
            sp.run(['objcopy','-O','binary','--only-section=.text',exe,section],check=True)
            sections[key]=hashlib.sha256(section.read_bytes()).hexdigest()
            timings[key]=[]
            sizes[key]=exe.stat().st_size

        for i in range(-2,args.rounds):
            shift=i%len(cases)
            for key,_ in cases[shift:]+cases[:shift]:
                start=time.perf_counter_ns()
                command=[d/key]+([example] if key.startswith('Rust') else [])+argv
                result=sp.check_output(command,timeout=15)
                elapsed=(time.perf_counter_ns()-start)/1e6
                assert list(map(int,result.split()))==expected,(example,key,result)
                if i>=0:timings[key].append(round(elapsed,4))
        medians={k:round(statistics.median(v),4) for k,v in timings.items()}
        results[example]=dict(expected=expected,median_ms=medians,bytes=sizes,text_sha256=sections,runs_ms=timings)
        print(example,medians,'unique standard code sections',len(set(sections[k] for k in (versions[0],versions[-1]))),file=sys.stderr)
print(json.dumps(dict(cpu=next(l.split(':')[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines()
                              if l.startswith('model name')),os=platform.system(),arch=platform.machine(),
                      gcc=sp.check_output(['gcc','-dumpfullversion'],text=True).strip(),python=platform.python_version(),
                      rustc=sp.check_output(["rustc","--version"],text=True).strip(),affinity=sorted(os.sched_getaffinity(0)),
                      rounds=args.rounds,warmups=2,order='rotating',workloads=results),indent=2))
