# Namak

Namak is an experimental typed language. You can run a program with the Python interpreter, then compile supported code through C11. Here is a complete program that counts newline bytes in a file.

```namak
fn main() {
    let input = read(0);
    print(count(input, c => c == 10));
}
```

**Source version 0.41.0** · [Packaged releases](https://github.com/novatsingh/Namak/releases/latest) · [Browser playground](https://novatsingh.github.io/Namak/#code) · [Language reference](LANGUAGE.md)

## Run the example

Use Python 3.11 or newer. The interpreter needs only the standard library. On Windows substitute `py -3` for `python3`.

```sh
git clone --depth 1 https://github.com/novatsingh/Namak.git
cd Namak
python3 namak.py --version
python3 namak.py run examples/lines.namak examples/meter.csv
```

The sample prints **4**. A last line without a newline would contribute zero to this count. [Open the example](examples/lines.namak) and change `10` to `44` to count commas.

To inspect the generated C and build a native executable on Linux with GCC, run the following in the checkout.

```sh
python3 namak.py emit examples/lines.namak > lines.c
python3 namak.py build --release --cc gcc --link dynamic examples/lines.namak -o lines
./lines examples/meter.csv
```

## What the compiler checks

Unsigned addition, subtraction and multiplication wrap by default. Use `--checked` for overflow checks or `--strict` to also check ownership, imports and host access. A strict program that reads a file needs `--allow read`. See [the guarantees and their limits](docs/guarantees.md) before running untrusted code.

| Native mode | Arithmetic and optimization |
| --- | --- |
| `--release` | Default optimization. Unsigned arithmetic wraps unless checked. |
| `--safe` | Stop on unsigned overflow and use conservative optimization. |
| `--tiny` | Optimize for executable size. |
| `--turbo` | Use host-specific optimizations and relaxed floating-point behavior. |

## Where to start

| Goal | Example | Runtime |
| --- | --- | --- |
| Process binary data | [NamakZip and NamakSearch](apps/README.md) | Native executable with the compiler runtime |
| Embed a small decision function | [Export a C header](docs/native-tools.md#export-a-c-header) | C11, no Namak runtime |
| Serve a JSON API | [Notes](docs/services.md) | Python and SQLite |
| Build a browser app | [Inkpad](docs/web.md) | WebAssembly and JavaScript |
| Share a UI across platforms | [Folio](docs/ui.md) | [Android](docs/android.md), [desktop and iOS previews](docs/platforms.md) |

Each target accepts a different subset of the language. The native tools use byte operations that the browser interpreter cannot run. For a walkthrough of the choices behind the file APIs, see [native tools](docs/native-tools.md).

## Native benchmarks

The [0.38–0.41 benchmark](bench/cpu41/README.md) compares four Namak versions with Rust, C++, Zig, Go and Blood on the same AMD EPYC 9V74 core. With [x86-64-v3 builds](bench/cpu41/results/x86-64-v3.svg), counting commas and newlines in 64 MiB fell from 13.47 ms in 0.38 to 10.33 ms in 0.41. A [separate AVX2 comparison](bench/cpu41/README.md#what-if-c-uses-explicit-avx2) puts hand-vectorized C++ within 7% of Namak on all five file scans.

The largest [portable build](bench/cpu41/results/portable.svg) improvement came from automatic SIMD selection in 0.39. Counting words in varied text fell from 142.87 ms in 0.38 to 10.60 ms in 0.41. With AVX2 available at compile time, the respective times were 10.65 and 10.30 ms.

The [Namak 0.38 comparison](bench/six38/README.md) covers Rust, C++, Zig, Go and Blood on one AMD EPYC 9V74 logical CPU. Namak led the trial-division test. Go counted newlines fastest. Rust led word counting on repeated rows and Zig led on varied text. The [chart](bench/six38/chart.svg), source and all 1,440 timings are available in the benchmark directory.

Mapping the input helped the [line counter](bench/lines.py) finish quickly but increased resident memory. Rust led on word counting in the [separate 0.31 comparison](docs/rust-bench.md). The [0.37 application measurements](bench/native37/README.md) compare two versions of each application, including changes to the source. Recompiling the same program is a different experiment.

## Work on the compiler

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements-isolate.txt
make full-test
```

The full suite targets Linux x86-64-v3 or newer with GCC, Make and local loopback access. Install Node for browser execution checks. Run `make test-apps` to build and exercise both CLI tools separately. [CI](https://github.com/novatsingh/Namak/actions/workflows/test.yml) also checks interpreter behavior on Windows and macOS.

[Compiler guide](CONTRIBUTING.md) · [Release history](CHANGELOG.md) · [VS Code](editor/README.md) · [Safety and downloads](docs/safety.md) · [MIT license](LICENSE) · [Attribution](NOTICE)
