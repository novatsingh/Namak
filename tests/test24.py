"""Check the shared interface on native and WebAssembly backends."""
import subprocess as sp,sys,tempfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import namak,viewgen,web
funcs=namak.Parser((root/'examples/ui/folio.namak').read_text(encoding='utf8')).parse()
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    f=d/'test.cpp'
    f.write_text(viewgen.generate(funcs)+"""
#include <cassert>
using namespace namak;
int main(){
    draw("5");press(7);press(2);
    assert(controls.at(3).text=="10 pages to your goal of 15");
    press(7);press(5);press(2);
    assert(controls.at(1).text=="5");
    press(7);press(5);press(3);
    assert(controls.at(3).text=="15 pages to your goal of 15");
}
""",encoding='utf8')
    sp.run(['c++','-std=c++17',f,'-o',d/'native'],check=True)
    sp.run([d/'native'],check=True)
    web.build(funcs,d/'web',None,'Folio')
    if shutil.which('node'):sp.run(['node',root/'tests/ui.js',d/'web/index.html'],check=True,timeout=10)
print('Shared UI passed native and browser build checks.')
