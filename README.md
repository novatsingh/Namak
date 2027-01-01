<a href="https://novatsingh.github.io/Namak/#code"><img src="docs/banner.svg" width="100%" alt="Namak 0.37.0 · Build apps with a typed language."></a>

<p align="center">
  <a href="https://github.com/novatsingh/Namak/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/novatsingh/Namak?style=flat-square&amp;labelColor=213b32&amp;color=287754"></a>
  <a href="https://github.com/novatsingh/Namak/actions/workflows/test.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/novatsingh/Namak/test.yml?branch=main&amp;style=flat-square&amp;labelColor=213b32&amp;color=287754"></a>
  <a href="https://github.com/novatsingh/Namak/releases"><img alt="Release downloads" src="https://img.shields.io/github/downloads/novatsingh/Namak/total?style=flat-square&amp;labelColor=213b32&amp;color=287754"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-23513d?style=flat-square&amp;labelColor=213b32&amp;color=287754"></a>
</p>

<p align="center"><a href="https://novatsingh.github.io/Namak/#code"><strong>Run Namak in your browser ↗</strong></a> · <a href="#quick-start">Quick start</a> · <a href="https://github.com/novatsingh/Namak/releases/latest">Downloads</a> · <a href="#measurements">Benchmarks</a> · <a href="docs/ROADMAP.md">Roadmap</a> · <a href="https://colab.research.google.com/github/novatsingh/Namak/blob/main/demo.ipynb">Colab</a></p>

Write a command-line tool, a web app or a native interface in Namak. The [playground](https://novatsingh.github.io/Namak/#code) runs the compiler locally in your browser. Pick Fibonacci, press **Run code** and change `20` to `21`. The output should change from `6765` to `10946`.

[Language reference](LANGUAGE.md) · [VS Code](editor/README.md) · [Web tutorial](docs/web.md) · [Android tutorial](docs/android.md) · [Live Folio app](https://novatsingh.github.io/Namak/folio/)

## Native tools in the 0.37 source preview

Build [NamakZip and NamakSearch 0.4](apps/README.md) from Namak source. The [native guide](docs/native-tools.md) explains SIMD byte scans, generic functions and overlapping buffer operations. See [the 0.34 comparison](bench/native37/README.md) for the latest measurements and [the original 0.31 baseline](bench/native34/README.md) for the earlier changes. The download links below refer to published releases.

## Safety and diagnostics

| Version | What you can try |
| --- | --- |
| **0.31** | [Run a console program in WebAssembly isolation](docs/isolation.md) on Windows, macOS or Linux. |
| **0.30** | [Spawn workers and join each task once](docs/guarantees.md#thread-safety-and-task-lifetimes--030). Strict mode checks effects across helper calls. |
| **0.29** | [Move an array, borrow a view or clone a JSON subtree](docs/guarantees.md). Strict mode tracks ownership and arena lifetimes. |

Use [the safety guide](docs/safety.md) to choose arithmetic behavior, review program limits and verify compiler downloads. The [0.31 release](https://github.com/novatsingh/Namak/releases/tag/v0.31.0) includes a compiler archive, VS Code extension and tested Folio previews.

```sh
python3 namak.py check --json examples/inventory_checked.namak
python3 namak.py run --checked examples/inventory_checked.namak
python3 namak.py check --strict examples/borrow.namak
```

Choose `--strict` for new programs. It checks arithmetic, mutable array access, imported module locks and declared host permissions. A file reader needs `--allow read`. The [playground](https://novatsingh.github.io/Namak/#code) runs in strict mode. For a separate console worker, [install the isolation runtime](docs/isolation.md) and run `python namak.py isolate --engine wasm examples/hello.namak`.

[See the 0.25 through 0.28 speed comparison](docs/performance.md) · [Read the 960-case Rust arithmetic test](tests/rust_agreement.py)

## Folio · one Namak app across five platforms

<p align="center"><a href="https://novatsingh.github.io/Namak/folio/"><img src="https://novatsingh.github.io/Namak/android.png" width="220" alt="Folio on Android"> &nbsp; <img src="https://novatsingh.github.io/Namak/ios.png" width="220" alt="Folio in iOS Simulator"></a></p>

[Shared UI tutorial](docs/ui.md) · [Open the release](https://github.com/novatsingh/Namak/releases/tag/v0.31.0) · [Download Folio.html](https://github.com/novatsingh/Namak/releases/download/v0.31.0/Folio.html)

[**Download Folio.apk**](https://github.com/novatsingh/Namak/releases/download/v0.31.0/Folio.apk) · [Android guide](docs/android.md) · [Read the Namak source](examples/ui/folio.namak)

Track pages as you read, undo a tap and pick up where you left off. Folio uses native Android controls and local storage. The preview supports Android 8+ on ARM64 and x86-64.

[Windows x64](https://github.com/novatsingh/Namak/releases/download/v0.31.0/Folio-Windows-x64.zip) · [macOS Universal](https://github.com/novatsingh/Namak/releases/download/v0.31.0/Folio-macOS-Universal.zip) · [iOS Simulator and build guide](docs/platforms.md)

[Android screenshot](https://github.com/novatsingh/Namak/releases/download/v0.31.0/Folio-Android.png) · [iOS Simulator screenshot](https://github.com/novatsingh/Namak/releases/download/v0.31.0/Folio-iOS.png) · [Release checks](https://github.com/novatsingh/Namak/actions/workflows/test.yml)

These are development previews. Windows is unsigned, the Mac app is ad hoc signed and the iOS ZIP is for Simulator only.

## Download an offline web example

[**Download Inkpad**](https://github.com/novatsingh/namak/releases/download/v0.22.0/Namak-Inkpad.html) · [Read the source](examples/web/notes.namak) · [Build your own app](docs/web.md)

Open the downloaded HTML file in a modern browser. Write a note, save it and refresh. The file includes the compiled WebAssembly and its JavaScript runtime. It works offline. Storage depends on your browser settings.

| What you want to build | How to start | What runs it |
| --- | --- | --- |
| An Android app | [Folio](docs/android.md) · `build --android` | Android Views and a native library |
| A desktop app | [Packaging](docs/platforms.md) · `--windows` or `--macos` | Win32 or AppKit |
| An iOS preview | [Simulator guide](docs/platforms.md) · `--ios` | UIKit |
| An interactive web page | [Inkpad](docs/web.md) · `build --web` | WebAssembly and JavaScript |
| A JSON API or command-line app | [Notes](docs/services.md) · `run` or `build --app` | Python 3.11+ with SQLite |
| A native computation tool | [Line counter](examples/lines.namak) · `build` | A compiled executable |

Each target supports a different set of functions.

## Build an application

Run the [notes API](examples/notes.namak) with `python3 namak.py run examples/notes.namak 8080`. Open [your local notes](http://127.0.0.1:8080/api/notes) to see the saved JSON. [Add a note from a second terminal](docs/services.md).

Try the [contacts program](examples/contacts.namak) to clean Unicode names and save a JSON file. [Read the application guide](docs/applications.md) for lists, dictionaries, files and portable Python packages.

## Quick start

Run your first program with **Python 3.11 or newer**. The interpreter uses the standard library. You can also [run the notebook in a browser](https://colab.research.google.com/github/novatsingh/namak/blob/main/demo.ipynb) without installing anything locally.

```sh
git clone --depth 1 https://github.com/novatsingh/namak.git
cd namak
```

| Your computer | Run the [Fibonacci example](examples/hello.namak) |
| --- | --- |
| Windows · PowerShell | `py -3 namak.py run examples/hello.namak` |
| macOS · Terminal | `python3 namak.py run examples/hello.namak` |
| Linux · Terminal | `./namak run examples/hello.namak` |

```text
Hello from Namak!
6765
```

The [application test matrix](https://github.com/novatsingh/Namak/actions/workflows/test.yml) covers Windows, macOS and Ubuntu with Python 3.12. Native compilation needs a C toolchain. The full compiler suite was tested on Debian x86-64 with GCC. See [test coverage](docs/testing.md) and the [latest checks](https://github.com/novatsingh/namak/actions).

## Read a file in four lines

[This program](examples/lines.namak) counts newline bytes. Each `c` is a byte in the input, and `10` is the newline character.

```rust
fn main() {
    let input = read(0);
    print(count(input, c => c == 10));
}
```

```sh
python3 namak.py run examples/lines.namak examples/meter.csv
```

The sample prints **4**. On Windows, replace `python3` with `py -3`.

## Build a native executable

From a Bash shell with GCC installed, check the program, inspect the optimizations and compile it through C11.

```sh
./namak check examples/lines.namak
./namak explain examples/lines.namak
./namak build examples/lines.namak --release --cc gcc --link dynamic -o lines
./lines examples/meter.csv
```

The interpreter checks floating-point arithmetic. Unsigned operations wrap by default. Use `--checked` or `build --safe` to stop on overflow. Compile trusted code in a dedicated folder. A build can replace its chosen output.

| Build flag | When to use it |
| --- | --- |
| `--safe` | Checked arithmetic and conservative optimization |
| `--release` | Default checked native build |
| `--turbo` | Host-specific optimization with relaxed floating-point behavior |
| `--tiny` | Optimize the linked program for size |

## Measurements

### Namak 0.31 and Rust

Median wall time over 24 runs on one AMD EPYC core. Both file programs map the same 64 MiB input. Lower is better.

| Workload | 0.28 strict | 0.31 strict | Rust release | Rust checked |
| --- | ---: | ---: | ---: | ---: |
| Newlines | 17.81 ms | **17.63 ms** | 31.61 ms | 36.06 ms |
| Lines, words and bytes | 88.08 ms | 87.85 ms | **58.01 ms** | 66.99 ms |
| Primes below 200,000 | 16.49 ms | **16.49 ms** | 26.63 ms | 26.65 ms |

Strict Namak emitted the same machine-code sections across versions on these examples. Rust led on word counting. [Method, raw timings and reproduction steps](docs/rust-bench.md)

### Earlier streaming comparison

![Newline count on 64 MiB, median elapsed time in milliseconds](docs/measurements.svg)

| Program | Median wall time | Median peak resident memory |
| --- | ---: | ---: |
| Namak | 12.386 ms | 66,000 KiB |
| C compiled with GCC | 18.642 ms | 640 KiB |
| CPython | 51.182 ms | 6,016 KiB |

Namak finished first on this task and used the most resident memory. It maps the file while both comparison programs stream 64 KiB chunks. The figures include process startup and warm filesystem caches. They describe these three implementations on one machine.

Run `python3 bench/lines.py` from the project root on Linux with GCC. The [harness](bench/lines.py) builds all three programs, generates the input, rotates run order and checks for 4,194,304 newlines. It excludes one warm-up and keeps nine runs. [Inspect each timing and memory measurement](docs/lines.json).

## How it works

```mermaid
flowchart LR
    A[.namak source] --> B[Parser and type checker]
    B --> C[Interpreter]
    B --> D[C11 and native toolchain]
    B --> E[WebAssembly and browser host]
    B --> F[Platform UI adapters]
```

See [shared UI](docs/ui.md), [local services](docs/services.md) and [the lab build](lab/README.md).

## Test the compiler

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements-isolate.txt
make test
make full-test
```

The quick test covers native output, applications, local services and browser compilation. Install Node to include WebAssembly execution. The full suite needs Linux x86-64-v3 or newer, GCC, Make and access to a local loopback socket. [Test notes](docs/testing.md) include the recorded checks and the optional tensor test.

## Explore

- [Language reference](LANGUAGE.md) covers types, records, imports and memory.
- [Meter example](examples/meter.namak) reads a CSV column with a locked local module.
- [Vector arithmetic](examples/features19.namak) exercises a parallel floating-point loop. Set `NAMAK_THREADS` to limit workers.
- [VS Code extension](editor/README.md) adds highlighting, build commands and diagnostics. [Download the extension](https://github.com/novatsingh/namak/releases/download/v0.31.0/Namak-0.31.0.vsix).

Existing SALT programs should move to `.namak` including imported files. Update tool and environment names, then regenerate module locks using `./namak lock path/to/main.namak`. Rebuild any external library bindings using the new `namak_` symbol prefix.

See [MIT terms](LICENSE), [data attribution](NOTICE) and [contribution guidelines](CONTRIBUTING.md).

---

**Explore the Namak projects** &nbsp; **Namak** &nbsp; · &nbsp; [NamakTTS](https://github.com/novatsingh/namaktts) &nbsp; · &nbsp; [NamakASR Live](https://github.com/novatsingh/namakasr)
