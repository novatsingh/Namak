# Run a console program in isolation

Namak 0.31 offers two engines. Use the portable engine for the same console subset on Windows, macOS and Linux. On Linux you can also run the restricted interpreter, which supports array operations. Select the engine explicitly for reproducible results.

## Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --require-hashes -r requirements-isolate.txt
.\.venv\Scripts\python.exe namak.py isolate --engine wasm examples/hello.namak
```

## macOS and Linux

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements-isolate.txt
python namak.py isolate --engine wasm examples/hello.namak
```

Both commands should print `Hello from Namak!` and `6765`. Python 3.11 or newer and a matching Wasmtime wheel are required. Use the same Python to run `tests/test31.py`. Other compiler commands do not require Wasmtime.

## What runs

The parent reads one regular file up to 64 KiB. A fresh Python process in a temporary directory parses it with checked arithmetic and strict ownership rules. No project modules are loaded. The compiler emits WebAssembly for supported programs. A new Wasmtime store accepts only numeric min/max, checked unsigned arithmetic, and printing scalars and string literals. No WASI, files, sockets, host environment, tasks, guest tables or linear memory are exposed to the guest. Generated Wasm runs only after the host checks all imports.

Try helpers with `u64` and `bool`, conditionals and loops. Arrays, JSON, interactive services and platform UI are outside the portable subset. Use an ordinary trusted project for these features.

| Control | Portable engine | Linux interpreter |
| --- | --- | --- |
| Engine | `--engine wasm` | `--engine linux` |
| Default | Windows and macOS | Linux with libseccomp2 |
| Output | 32 KiB, released on success | 32 KiB, released on success |
| Time | `--seconds` from 1 to 30 plus one startup second | Same wall deadline and a CPU limit |
| Fuel | `--fuel` from 1 to 100 million, default 20 million | Unavailable |
| Memory | Guest linear memory is disabled. `--memory-mib` cannot enable it or cap host RSS. | `--memory-mib` limits process address space, default 128 MiB |

Fuel is Wasmtime's execution budget. Fuel does not measure milliseconds or cover Python parsing, JIT compilation or host operations. The parent enforces a wall deadline across the worker. Missing dependencies, denied operations, traps and exhausted budgets stop the run without retrying in the ordinary interpreter.

The portable engine isolates guest execution. The compiler, Python, Wasmtime and the host callbacks remain trusted and have the privileges of the calling account. It does not put the entire process in an OS sandbox. Use separate operating-system isolation for untrusted projects and shared services. No mobile isolation support is claimed. [Linux policy](safety.md) · [Ownership and tasks](guarantees.md) · [Wasmtime security model](https://docs.wasmtime.dev/security.html)
