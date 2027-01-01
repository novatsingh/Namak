# Testing Namak 0.22.0

The compiler ran on Debian 13, Python 3.12.16 and GCC 14.2.0. The following results cover different checks and should be read separately.

| Command | Observed result |
| --- | --- |
| `python3 tests/tests.py` | 689 portable checks passed |
| `python3 tests/test17.py` | 74 regression checks passed |
| `python3 tests/test18.py` | Array, floating-point, HTTP boundary and cache checks passed |
| `python3 tests/test19.py` | 675 process checks passed, including 120 inputs across four modes |

## Application and browser tests

| Command | What it verifies |
| --- | --- |
| `python3 tests/test20.py` | Unicode, JSON, invalid inputs, file safety and standalone Python archives |
| `python3 tests/test21.py` | GET and POST requests, background tasks, SQLite parameter binding and restart persistence |
| `python3 tests/test22.py` | WebAssembly output, unsupported operations and parity with the interpreter when Node is available |
| `python3 tests/browser.py` | Offline and SQLite-backed Inkpad in Chrome. Requires Playwright and a browser. See the [setup instructions](web.md#tests). |

The [browser run](https://github.com/novatsingh/namak/actions/runs/53112327368/job/164468812206) exercised offline mode at 390 × 844 and local SQLite at 1280 × 800. Both passed saving, reload, ordering, plain text rendering, Unicode and length limits. These are browser viewport sizes. No physical phone or Android package was tested.

See the release checks for [0.20](https://github.com/novatsingh/namak/actions/runs/53111758557), [0.21](https://github.com/novatsingh/namak/actions/runs/53111921750) and [0.22](https://github.com/novatsingh/namak/actions/runs/53112327332) for platform coverage.

## Earlier tensor results from 0.19.0

Use a clean directory for generated outputs. Run these commands from the project root on an AVX2, F16C and FMA capable CPU.

```sh
dir=$(mktemp -d)
./namak tensor x86 -o "$dir/namak_tensor.h"
gcc -I"$dir" -march=native -O2 tensor/test.c -lm -o "$dir/test"
"$dir/test"
```

The x86 test passed FP16, FP32 and signed INT8 comparisons plus AVX-512 VNNI tiles on the release host. The [Windows and macOS checks](https://github.com/novatsingh/namak/actions/runs/53109199512) cover the Python interpreter only. The GPU backend was not tested. The optional `cuda/test.py` requires a CUDA driver and a locally built `cuda/count.cubin` from the included PTX.
