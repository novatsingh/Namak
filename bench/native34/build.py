"""Build control and current binaries for measure.py with matched target options."""
from pathlib import Path
import hashlib,sys,subprocess as sp

here=Path(__file__).resolve().parent
out,*versions=[Path(a).resolve() for a in sys.argv[1:]]
if len(versions)!=4:raise SystemExit('build.py OUTPUT SOURCE31 SOURCE32 SOURCE33 SOURCE34')
out.mkdir(parents=True,exist_ok=True)
sp.run(['gcc','-O2',here/'time_exec.c','-o',out/'timer'],check=True)
for v,compiler in enumerate(versions,31):
    cmd=[sys.executable,compiler/'namak.py']
    assert sp.check_output([*cmd,'--version'],text=True).strip()==f'Namak 0.{v}.0'
    def build(src,name):
        exe=out/name
        sp.run([*cmd,'build','--release','--cpu','portable','--cc','gcc','--link','dynamic',
                src,'-o',exe],check=True)
        print(hashlib.sha256(exe.read_bytes()).hexdigest(),name)
    for a in ['namaksearch','namakzip']:
        build(here/'baseline'/(a+'.namak'),a+str(v)+('-old' if v!=31 else ''))
        if v==34:build(here.parents[1]/'apps'/(a+'.namak'),a+'34')
    build(here/'baseline/window.namak' if v==31 else here.parents[1]/'examples/stream32.namak','window'+str(v))
