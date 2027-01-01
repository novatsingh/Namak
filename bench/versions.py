"""Interleave compiler versions on identical CPU workloads, including process startup."""
import argparse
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
parser.add_argument('projects', nargs=4, type=Path, help='Paths to 0.25, 0.26, 0.27, 0.28')
parser.add_argument('--rounds', type=int, default=20)
args = parser.parse_args()
if args.rounds < 5:
    parser.error('use five or more measured rounds')
versions = [(p/'VERSION').read_text().strip() for p in args.projects]
assert versions == ['0.25.0','0.26.0','0.27.0','0.28.0']
cases = list(zip(versions,args.projects))+[('0.28.0 strict',args.projects[-1])]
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
                result=sp.check_output([d/key,*argv],timeout=15)
                elapsed=(time.perf_counter_ns()-start)/1e6
                assert list(map(int,result.split()))==expected,(example,key,result)
                if i>=0:timings[key].append(round(elapsed,4))
        medians={k:round(statistics.median(v),4) for k,v in timings.items()}
        results[example]=dict(expected=expected,median_ms=medians,bytes=sizes,text_sha256=sections,runs_ms=timings)
        print(example,medians,'unique standard code sections',len(set(sections[k] for k in versions)),file=sys.stderr)
print(json.dumps(dict(cpu=next(l.split(':')[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines()
                              if l.startswith('model name')),os=platform.system(),arch=platform.machine(),
                      gcc=sp.check_output(['gcc','-dumpfullversion'],text=True).strip(),python=platform.python_version(),
                      rounds=args.rounds,warmups=2,order='rotating',workloads=results),indent=2))
