"""Exercise the actual generated application model before Android packaging."""
import subprocess as sp,sys,tempfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import namak,viewgen

src=(root/'examples/ui/folio.namak').read_text(encoding='utf8')
code=viewgen.generate(namak.Parser(src).parse())
for bad in ['fn main(){ui_action("a","x",nope);}','fn main(){ui_progress("a",1);}',
            'fn main(){ui_title(read_text("file"));}']:
    try:viewgen.generate(namak.Parser(bad).parse())
    except (ValueError,namak.Error):pass
    else:raise AssertionError(bad)
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'test.cpp'
    f.write_text(code+"""
#include <cassert>
using namespace namak;
int main(){
    draw("");
    assert(controls.at(1).text=="0");
    press(4);assert(state=="1");
    press(5);assert(state=="6");
    press(6);assert(state=="5");
    draw(state);assert(controls.at(1).text=="5");
    draw("0");press(6);assert(state=="0");
    draw("29");press(4);assert(controls.at(2).text=="100");
    assert(controls.at(3).text.find("Goal reached")==0);
    assert(!is_u64("18446744073709551616"));
    return 0;
}
""",encoding='utf8')
    exe=Path(tmp)/'model'
    sp.run(['c++','-std=c++17',f,'-o',exe],check=True)
    sp.run([exe],check=True)
print('Native state, callbacks, bounds, redraw and invalid programs passed.')
