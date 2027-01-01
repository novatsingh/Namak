# Testing Namak

[Install the pinned Wasmtime package in a virtual environment](isolation.md) first. Run `make full-test` on x86-64 Linux with Python 3.11+, GCC, a C++17 compiler, binutils, libseccomp2, Node and development libraries for zlib and SQLite. Run `python3 tests/rust_agreement.py` with Rust installed to check 960 arithmetic outcomes against both engines. See [performance](performance.md) and [the current matrix](https://github.com/novatsingh/Namak/actions/workflows/test.yml).

- `tests/test26.py` checks unsigned overflow, wrapping, short-circuit behavior, JSON errors, archives, Wasm, C and C++ generation.
- `tests/test27.py` checks ownership restrictions and the Linux execution policy. On other systems an explicit `--engine linux` request must fail.
- `tests/test28.py` checks module locks, permission groups, ELF properties and conservative counter optimization.
- The release workflow gates publication on Linux, Windows and macOS tests, browser behavior, native app launches, an Android emulator and an iOS simulator. The compiler and previews use GitHub build provenance. Separate checks exercise the public playground and speech service.

## Compiler and application checks

- `python3 tests/test_header.py` compiles a standalone decision function and exercises both overflow policies.
- `make test-apps` builds NamakZip and NamakSearch in a temporary directory. The tests compare decompressed bytes and search results against Python reference implementations.
- Tests 32 through 37 cover native I/O, integer layout, parallel reductions, byte operations, generic functions and overlapping buffers.
- [CPU dispatch](../tests/test39.py) checks 108 combinations of size, operation and ISA cap.
- [Training](../tests/test40.py) checks output preservation and profile selection. The dual-compiler test needs the Clang profiling runtime and llvm-profdata.
- [Optimizer checks](../tests/test41.py) cover legal and rejected scan fusion, byte-index proofs, overflow boundaries and scalar simplification.
- [The 0.41 benchmark](../bench/cpu41/README.md) compares two target configurations. It is separate from the correctness suite.
- `python3 tests/test29.py` checks [ownership and lifetime rules](guarantees.md).
- `python3 tests/test30.py` checks worker restrictions, joins and repeated task outputs.
- `python3 tests/test31.py` exercises the portable console worker, including fuel exhaustion, output limits and denied host calls.
- [Compare to Rust](rust-bench.md) on Linux x86-64 using the included harness.

## Earlier 0.25 release evidence


## Shared UI and packaging

The [0.25 release jobs](https://github.com/novatsingh/Namak/actions/runs/53114786573) build the same [Folio source](../examples/ui/folio.namak) for each host. The [compiler checks](https://github.com/novatsingh/Namak/actions/runs/53114786625) cover the interpreter and browser backend on Windows, macOS and Ubuntu.

| Target | Release check | Scope |
| --- | --- | --- |
| Android | Install the signed APK, launch the Activity, tap controls, restart, change goal, cancel and confirm reset | API 35 x86-64 emulator. ARM64 library built and packaged |
| Web | Open the generated HTML in Chrome, exercise Wasm callbacks and reload | Browser storage in a local test profile |
| Windows | Launch the packaged x64 executable and invoke the first native button | Win32, unsigned |
| macOS | Verify arm64 and x86_64 slices, launch the app and trigger the first native button | Universal binary, ad hoc signed |
| iOS | Install in iPhone 17 Simulator, launch, invoke the first button and verify state | Device ARM64 bundle compiled separately, no physical-device run |

The mobile checks do not measure performance or prove compatibility on a specific phone. Android previews use an independent ID and test certificate for each milestone. Only install the newest app for everyday testing.

Run `make test` for the quick checks. A C++17 compiler exercises the generated control model. Node runs WebAssembly fixtures. For platform packaging, follow the [native build guide](platforms.md). Earlier release checks cover [Android 0.23](https://github.com/novatsingh/Namak/actions/runs/53113049539) and [shared UI 0.24](https://github.com/novatsingh/Namak/actions/runs/53113263068).

The [Android emulator screenshot](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio-Android.png) and [iOS Simulator screenshot](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio-iOS.png) come from the release jobs. The Android APK is 266,847 bytes. Its signing certificate SHA-256 fingerprint is `84aaafb3235d642a4a57fb875e7222726ad8caec195cc12374b5bdc3429550f8`. For the hash of the APK itself, see [SHA256SUMS.txt](https://github.com/novatsingh/Namak/releases/download/v0.25.0/SHA256SUMS.txt).

## Native compiler regression checks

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
