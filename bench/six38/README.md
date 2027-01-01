# Namak 0.38 on one Linux CPU

Namak had the lowest median for trial division. Go led both newline scans. For the word counter, changing the input from repeated rows to varied whitespace moved Rust from first to last. Zig led on the varied input. Both passes produced the same winner in every case.

![Median elapsed times for six implementations on five cases](chart.svg)

## Results

Median wall time in milliseconds, including process startup. Each cell pools 48 observations from two passes of 24. Lower is faster. All 1,440 timed outputs matched the independent checks.

| Case | Namak | Rust | C++ | Zig | Go | Blood |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Newlines, repeated | 18.50 | 33.18 | 50.20 | 32.34 | **11.06** | 33.64 |
| Newlines, varied | 19.41 | 35.73 | 67.00 | 35.11 | **11.75** | 35.29 |
| Words, repeated | 95.02 | **60.05** | 98.77 | 76.51 | 76.24 | 94.95 |
| Words, varied | 139.62 | 223.88 | 102.58 | **79.23** | 190.75 | 183.61 |
| Primes | **16.29** | 26.82 | 30.71 | 25.78 | 17.86 | 26.87 |

On the repeated input, Namak counted newlines at 1.79 times the throughput of this Rust implementation. Go finished that case in 11.06 ms to Namak's 18.50 ms. The distinction between single-byte counting and tracking word boundaries matters. The lead over Rust on newlines disappeared when counting words on the same file.

Small gaps deserve caution. For example, Blood and Namak exchanged places between passes on the repeated word count. Their combined medians differ by less than a tenth of a millisecond.

[First pass](results.json) · [Reverse pass](reverse.json) · [Chart and quartile calculation](report.py)

## Reproduce

Use a Linux x86-64 checkout with the 0.38.0 compiler. The benchmark was added after the release tag. The [release source](https://github.com/novatsingh/Namak/tree/96e82b3bd74c66aa9cf5fd7d9de93fed590bc127) and the benchmark commit share the same compiler and examples. From this directory, choose a logical CPU in your affinity mask and run both commands on that CPU.

~~~sh
taskset -c 4 python3 run.py > forward-local.json
taskset -c 4 python3 run.py --reverse > reverse-local.json
python3 report.py forward-local.json reverse-local.json
~~~

The runner requires Python 3.11 or later, GCC and G++, rustc, Zig, Go and the Blood SDK with Clang available. Set BLOOD_CC if Clang has a versioned executable. Each run builds in a temporary directory. The report prints medians and quartiles and replaces chart.svg in the current directory. To regenerate the published chart without compiling, run the following.

~~~sh
python3 report.py results.json reverse.json
~~~

### Programs and builds

| Implementation | Source and settings |
| --- | --- |
| Namak 0.38.0 | [Newlines](../../examples/lines.namak), [words](../../examples/words.namak), [primes](../../examples/primes.namak). Separate executables built with GCC 14.2, --release, portable CPU and dynamic linking. |
| Rust 1.101.0 | [reference.rs](../reference.rs), opt-level 3, x86-64. Uses iterator filtering for newlines. |
| C++20 | [main.cpp](main.cpp), G++ 14.2, -O3, x86-64. Uses std::count. |
| Zig 0.14.1 | [main.zig](main.zig), ReleaseFast, baseline CPU. Uses a byte loop with integer increments. |
| Go 1.24.4 | [main.go](main.go), GOAMD64=v1, CGO disabled. Uses bytes.Count. |
| Blood 0.0.30 | [main.blood](main.blood), [package](package.blood), release, opt 3, generic CPU, Clang 19.1.7. Uses a byte loop. |

The [runner](run.py) sets NAMAK_THREADS and GOMAXPROCS to 1. The other five programs select their task from the command line. Portable build targets still allow optimized library routines and runtime CPU dispatch. Namak translates the two file operations to interval and transitions in its [runtime](../../compiler/runtime.h). These are small implementations using different compiler and library strategies. They do not establish the maximum performance of any language.

### Inputs and timing

- Both 64 MiB fixtures are generated before timing. The repeated file contains 4,194,304 copies of the same 16-byte row, “alpha beta 1234” followed by LF. The varied file uses a seeded generator (380) to mix letters, digits and ASCII whitespace. It is synthetic. Every 1 MiB block starts with a space and ends with LF.
- Newline counting reports the number of LF bytes. Word counting reports LF count, word count and file length. A word starts at a non-whitespace byte following whitespace or the start of the file. Whitespace means bytes 9–13 and 32. Each program maps the file read-only. The OS page cache is warm.
- The prime test checks integers from 0 through 199,999 by trial division, stopping at the first divisor or once d exceeds n/d. All six programs returned 17,984. A sieve would be a different algorithm.
- Before timing, each build must pass 12 file checks and five prime checks, including binary bytes and a final line with no LF. Python byte counts, split counts and known prime totals serve as independent checks. Every warm-up and recorded process must also return the expected output.
- Each pass starts with two warm-ups per case and implementation, followed by 24 measured rounds. The starting language rotates every round. The second pass reverses the language order before rotating. Cases run sequentially in the same order, so machine load may vary between cases.
- The [timer](../measure.c) uses CLOCK_MONOTONIC from just before fork through child exit. This includes startup, mapping, computation and printing. Compilation, fixture creation, warm-ups and output validation are outside the measured interval. No cold disk, compile-time or multicore claims follow from these runs.
- In each raw file, samples are ordered pairs of elapsed milliseconds and peak resident KiB, in round order. The host reports AMD EPYC 9V74, Linux 6.18.64. All processes inherit affinity to logical CPU 4. This was a shared environment with no exclusive CPU reservation or frequency lock.
