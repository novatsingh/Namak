![Namak](docs/banner.svg)

<p align="center"><strong>One typed language for mobile apps, desktop tools, web pages and local APIs.</strong></p>
<p align="center"><a href="https://colab.research.google.com/github/novatsingh/namak/blob/main/demo.ipynb"><b>Open in Colab</b></a> · <a href="#quick-start">Quick start</a> · <a href="LANGUAGE.md">Language guide</a> · <a href="editor/README.md">VS Code</a> · <a href="https://github.com/novatsingh/namak/releases">Downloads</a> · <a href="LICENSE">License</a></p>

## Folio · one Namak app across five platforms

[Shared UI tutorial](docs/ui.md) · [Open the release](https://github.com/novatsingh/Namak/releases/tag/v0.25.0) · [Download Folio.html](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio.html)

[**Download Folio.apk**](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio.apk) · [Android guide](docs/android.md) · [Read the Namak source](examples/ui/folio.namak)

Track pages as you read, undo a tap and pick up where you left off. Folio uses native Android controls and local storage. The preview supports Android 8+ on ARM64 and x86-64.

[Windows x64](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio-Windows-x64.zip) · [macOS Universal](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio-macOS-Universal.zip) · [iOS Simulator and build guide](docs/platforms.md)

[Android screenshot](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio-Android.png) · [iOS Simulator screenshot](https://github.com/novatsingh/Namak/releases/download/v0.25.0/Folio-iOS.png) · [Release checks](https://github.com/novatsingh/Namak/actions/runs/53114786573)

These are development previews. Windows is unsigned, the Mac app is ad hoc signed and the iOS ZIP is for Simulator only.

## Try Namak in a browser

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

The [0.25 application test matrix](https://github.com/novatsingh/namak/actions/runs/53114786625) covers Windows, macOS and Ubuntu with Python 3.12. Native compilation needs a C toolchain. The full compiler suite was tested on Debian x86-64 with GCC. See [test coverage](docs/testing.md) and the [latest checks](https://github.com/novatsingh/namak/actions).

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

The interpreter uses checked arithmetic for floating point. Unsigned integers wrap at 64 bits. Compile trusted code in a dedicated folder. A build can replace its chosen output.

| Build flag | When to use it |
| --- | --- |
| `--safe` | Conservative optimization and extra compiler protections |
| `--release` | Default checked native build |
| `--turbo` | Host-specific optimization with relaxed floating-point behavior |
| `--tiny` | Optimize the linked program for size |

## Test the compiler

```sh
make test
make full-test
```

The quick test covers native output, applications, local services and browser compilation. Install Node to include WebAssembly execution. The full suite needs Linux x86-64-v3 or newer, GCC, Make and access to a local loopback socket. [Test notes](docs/testing.md) include the recorded checks and the optional tensor test.

## Explore

- [Language reference](LANGUAGE.md) covers types, records, imports and memory.
- [Meter example](examples/meter.namak) reads a CSV column with a locked local module.
- [Vector arithmetic](examples/features19.namak) exercises a parallel floating-point loop. Set `NAMAK_THREADS` to limit workers.
- [VS Code extension](editor/README.md) adds highlighting, build commands and diagnostics. [Download the extension](https://github.com/novatsingh/namak/releases/download/v0.25.0/Namak-0.25.0.vsix).

Existing SALT programs should move to `.namak` including imported files. Update tool and environment names, then regenerate module locks using `./namak lock path/to/main.namak`. Rebuild any external library bindings using the new `namak_` symbol prefix.

See [MIT terms](LICENSE), [data attribution](NOTICE) and [contribution guidelines](CONTRIBUTING.md).

---

**Explore the Namak projects** &nbsp; **Namak** &nbsp; · &nbsp; [NamakTTS](https://github.com/novatsingh/namaktts) &nbsp; · &nbsp; [NamakSSR Fast](https://github.com/novatsingh/namakssr)
