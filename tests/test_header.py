"""Compile a self-contained header and verify overflow behavior at the CLI boundary."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

compiler = Path(__file__).resolve().parents[1] / 'namak.py'
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    source = root / 'fixture.namak'
    source.write_text("""
        fn next(x: u64) -> u64 { return x + 1; }
        fn choose(x: u64) -> u64 {
            var value = x;
            if x > 5 { value = 5; }
            return value;
        }
        fn main() { print(next(number(0))); }
    """)
    cli = [sys.executable, compiler]
    emit = cli + ['emit', source, '--strict', '--header']
    header = sp.check_output(emit + ['choose'])
    (root / 'choose.h').write_bytes(header)
    for name in ('main', 'missing', 'next'):
        result = sp.run(emit + [name], capture_output=True)
        assert result.returncode and b'--header' in result.stderr and not result.stdout, result
    (root / 'client.c').write_text("""
        #include "choose.h"
        #include "choose.h"
        int main(void) { return namak_choose(8) != 5 || namak_choose(1) != 1; }
    """)
    exe = root / 'client'
    sp.run(['gcc', '-std=c11', '-Werror', root / 'client.c', '-o', exe], check=True)
    sp.run([exe], check=True)
    for mode in ('--safe', '--release'):
        sp.run(cli + ['build', source, mode, '--cc', 'gcc', '--link', 'dynamic',
                      '-o', exe], check=True)
        result = sp.run([exe, str(2**64 - 1)], capture_output=True)
        if mode == '--safe':
            assert result.returncode and b'overflow' in result.stderr, result
        else:
            assert result.returncode == 0 and result.stdout == b'0\n', result
print('Standalone header and unsigned overflow policies passed')
