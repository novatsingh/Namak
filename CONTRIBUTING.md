# Working on Namak

Start with the smallest program that demonstrates the bug. Include the compiler version, build flags, platform, expected answer and actual output. For private reports use [SECURITY.md](SECURITY.md).

## Follow a program through the compiler

- [namak.py](compiler/namak.py) parses and type-checks the source. Compare `run` with `emit` before changing a code generator.
- [numeric.py](compiler/numeric.py), [native_io.py](compiler/native_io.py) and [parallel.py](compiler/parallel.py) define scalar, file and worker behavior. Keep the interpreter and native implementation in agreement.
- [generics.py](compiler/generics.py) specializes the token stream. [scalarssa.py](compiler/scalarssa.py) lowers pure expressions. Test a rejected input as well as a successful one.
- Browser imports are packaged by [lab/build.py](lab/build.py). Check the [playground](lab/README.md) when changing parser dependencies.

Add a focused regression under tests and run [the full suite](README.md#work-on-the-compiler). For changes to byte operations, run `make test-apps` on a clean checkout. Report skipped targets. The [roadmap](docs/ROADMAP.md) tracks outstanding work.

For performance changes, preserve the input and reference output. Report the hardware, toolchain, command, worker count, warm-ups, individual trials and memory. Separate the effect of compiler changes from edits to the program being compiled.
