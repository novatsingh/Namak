"""Compare equivalent new processes on the same 64 MiB fixture, including I/O."""
from pathlib import Path
import subprocess as sp,tempfile,statistics,sys,json,platform,os,time
ROOT=Path(__file__).resolve().parents[1]
if not sys.platform.startswith('linux'):sys.exit('Run on Linux with GCC and Python 3.11+')
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    src=d/'lines.c'
    src.write_text('''#include <stdio.h>
int main(int argc,char **argv){
    FILE *file=fopen(argv[1],"rb"); if(!file)return 1;
    static unsigned char buffer[65536];
    unsigned long long lines=0;
    size_t n;
    while((n=fread(buffer,1,sizeof buffer,file)))
        for(size_t i=0;i<n;++i)lines+=buffer[i]==10;
    printf("%llu\\n",lines);
    return ferror(file) || fclose(file);
}''')
    py=d/'lines.py'
    py.write_text('import sys\nwith open(sys.argv[1],"rb") as f:print(sum(b.count(b"\\n") for b in iter(lambda:f.read(65536),b"")))\n')
    fixture=d/'rows.txt'
    fixture.write_bytes((b'1234567890abcde\n' * (1<<22)))
    sp.run([sys.executable,ROOT/'namak.py','build',ROOT/'examples/lines.namak','--release','--link','dynamic','--cc','gcc','--cpu','portable','-o',d/'lines'],check=True)
    sp.run(['gcc','-O3',src,'-o',d/'c'],check=True)
    sp.run(['gcc','-O2',ROOT/'bench/measure.c','-o',d/'measure'],check=True)
    commands={'Namak':[d/'lines'],'GCC C':[d/'c'],'CPython':[sys.executable,py]}
    raw={name:[] for name in commands}
    for i in range(10):
        names=list(commands)
        for name in names[i%3:]+names[:i%3]:
            output,ms,rss=sp.check_output([d/'measure',*commands[name],fixture],text=True).split()
            assert int(output)==4194304
            if i:raw[name].append([float(ms),int(rss)])
    results={k:dict(median_ms=statistics.median(t[0] for t in v),median_peak_KiB=statistics.median(t[1] for t in v),runs=v) for k,v in raw.items()}
    print(json.dumps(dict(cpu=next(x.split(':')[1].strip() for x in open('/proc/cpuinfo') if x.startswith('model name')),python=platform.python_version(),gcc=sp.check_output(['gcc','-dumpfullversion'],text=True).strip(),input_bytes=fixture.stat().st_size,results=results),indent=2))
