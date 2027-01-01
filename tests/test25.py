"""Validate compiler entry points and native source generation on any host."""
import sys,subprocess as sp,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import namak,platforms
src=root/'examples/ui/folio.namak'
funcs=namak.Parser(src.read_text(encoding='utf8')).parse()
for target in ('windows.cpp','apple.mm'):
    code=platforms.source(funcs,'Folio 📖','org.namak.folio',target)
    assert 'fn_settings(' in code and 'fn_main()' in code
    assert 'WebView' not in code
with tempfile.TemporaryDirectory() as tmp:
    for target in ('--windows','--macos','--ios','--ios-device'):
        path=Path(tmp)/('test.exe' if target=='--windows' else 'test.app')
        path.touch(exist_ok=True)
        p=sp.run([sys.executable,root/'namak.py','build',src,target,'-o',path],capture_output=True)
        assert p.returncode and b'output already exists' in p.stderr
print('Package targets, native source generation and overwrite guards passed.')
