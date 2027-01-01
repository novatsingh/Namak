# Testing 0.19.0

The renamed compiler ran on Debian 13, Python 3.12.16 and GCC 14.2.0. The following results cover different checks and should be read separately.

| Command | Observed result |
| --- | --- |
| `python3 tests/tests.py` | 689 portable checks passed |
| `python3 tests/test17.py` | 74 regression checks passed |
| `python3 tests/test18.py` | Array, floating-point, HTTP boundary and cache checks passed |
| `python3 tests/test19.py` | 675 process checks passed, including 120 inputs across four modes |

## Tensor backend

Use a clean directory for generated outputs. Run these commands from the project root on an AVX2, F16C and FMA capable CPU.

```sh
dir=$(mktemp -d)
./namak tensor x86 -o "$dir/namak_tensor.h"
gcc -I"$dir" -march=native -O2 tensor/test.c -lm -o "$dir/test"
"$dir/test"
```

The x86 test passed FP16, FP32 and signed INT8 comparisons plus AVX-512 VNNI tiles on the release host. No GPU or Windows result is claimed. The optional `cuda/test.py` requires a CUDA driver and a locally built `cuda/count.cubin` from the included PTX.
