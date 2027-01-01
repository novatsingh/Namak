"""Rebuild applications with each compiler and verify the unchanged-source controls."""
import hashlib,subprocess as sp,sys
from pathlib import Path
here=Path(__file__).resolve().parent
out,*roots=map(lambda p:Path(p).resolve(),sys.argv[1:])
if len(roots)!=4:raise SystemExit('build.py OUTPUT V34 V35 V36 V37')
out.mkdir(exist_ok=True,parents=True)
sp.run(['gcc','-O2',here.parent/'native34/time_exec.c','-o',out/'timer'],check=True)
for v,root in enumerate(roots,34):
    cli=[sys.executable,root/'namak.py']
    assert sp.check_output([*cli,'--version'],text=True).strip()==f'Namak 0.{v}.0'
    def build(source,name):
        dest=out/name
        sp.run([*cli,'build','--release','--cc','gcc','--link','dynamic','--cpu','portable',source,'-o',dest],check=True)
        print(hashlib.sha256(dest.read_bytes()).hexdigest(),name,flush=True)
    for tool in ['namaksearch','namakzip']:
        build(roots[0]/'apps'/(tool+'.namak'),tool+str(v)+('-control' if v==37 else ''))
        if v==37:build(root/'apps'/(tool+'.namak'),tool+'37')
    if v>=35:build(root/'examples/bytes35.namak','bytes'+str(v))
