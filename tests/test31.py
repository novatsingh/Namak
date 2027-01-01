"""Check portable isolation on Linux, Windows and macOS."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]


def run(source, *args, error=None, default=False):
    flags = [] if default else ['--engine','wasm']
    result = subprocess.run([sys.executable,root/'namak.py','isolate',*flags,source,*args],
                            capture_output=True, timeout=15, encoding='utf8')
    if error:
        assert (result.returncode == 1 and not result.stdout and
                error in result.stderr and 'Traceback' not in result.stderr), result
    else:
        assert result.returncode == 0 and not result.stderr, result
        return result.stdout


hello = root/'examples/hello.namak'
assert run(hello) == 'Hello from Namak!\n6765\n'
if sys.platform != 'linux':
    assert run(hello, default=True) == 'Hello from Namak!\n6765\n'
run(hello, '--fuel', '0', error='fuel')
run(hello, '--memory-mib', '1', error='MiB')
run(hello, '--seconds', '0', error='seconds')
run(hello, '--fuel', '1', error='fuel')
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp)/'demo.namak'
    src.write_text('fn main(){print("नमक");print(true);print(max(0,18446744073709551614)+1);'
                   'print((5*4-2)/2);}',encoding='utf8')
    assert run(src) == 'नमक\ntrue\n18446744073709551615\n9\n'
    for code, error in [
        ('print(0-1);', 'overflow'),
        ('print(18446744073709551615+1);', 'overflow'),
        ('print(18446744073709551615*2);', 'overflow'),
        ('print(1/0);', 'zero'),
        ('while true {}', 'fuel'),
        ('for i in 0..12000 {print(1234);}', '32 KiB'),
        ('print(read_text("data"));', '--allow read'),
        ('write_text("data","x");', '--allow write'),
        ('print(http_get("https://example.org"));', '--allow network'),
        ('print(number(0));', 'unavailable'),
        ('let x=array(1,0);print(x[0]);', 'unsupported'),
        ('print(missing);', 'unknown'),
        (' ' * 65537, '64 KiB'),
    ]:
        src.write_text('fn main(){print(1);'+code+'}', encoding='utf8')
        run(src, error=error)
print('Portable Wasm isolation, unsigned arithmetic, budgets and host policy passed.')
