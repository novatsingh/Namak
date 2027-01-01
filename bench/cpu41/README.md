# Namak 0.38 through 0.41 on one CPU

Counting words in a 64 MiB file of varied text took **142.87 ms in 0.38 and 10.60 ms in 0.41** with portable builds. Most of that change came from runtime CPU selection in 0.39. With an explicit x86-64-v3 target, 0.38 already used AVX2 and the same comparison was **10.65 to 10.30 ms**.

The clearest new gain at x86-64-v3 was counting two delimiters. Version 0.41 read the file once for both counts. Median time fell from 13.47 to 10.33 ms against 0.38, a 23% reduction. Median peak RSS stayed near 64.4 MiB with the file mapped. The executable grew from 22,280 to 26,256 bytes.

## Matched CPU targets

![Median process times for nine implementations at x86-64-v3](results/x86-64-v3.svg)

On these six cases, 0.41 finished ahead of the five external reference programs by median time. The chart includes the four Namak versions, so the marker can land on an older version. The prime medians for 0.38 and 0.41 differ by just three microseconds before rounding.

Five cases measure byte scans. Namak recognizes those operations and supplies specialized vector code. Most reference programs use loops or library functions. Matching compiler targets does not give each implementation the same algorithm for using SIMD.

### What if C++ uses explicit AVX2?

In a separate paired run, [C++ intrinsics](avx2.cpp) brought every scan within 7% of Namak. Each row is a fresh comparison with 36 runs per program on logical CPU 4, alternating which ran first. Both used GCC 14.2 at -O3 targeting x86-64-v3. The Namak executable hashes match the main run. Compare within each row because host load changed between runs.

| Task | Namak 0.41 (ms) | C++ (ms) |
| --- | ---: | ---: |
| Newlines, repeated | 8.190 | 8.268 |
| Newlines, varied | 7.990 | 7.973 |
| Words, repeated | 9.476 | 9.703 |
| Words, varied | 8.937 | 9.507 |
| Commas and LF | 8.150 | 8.346 |
| Primes, unchanged scalar C++ | 16.176 | 30.328 |

The middle 50% of timings overlap for all five scans. C++ had a slightly lower median on varied newlines. The useful result here is that ordinary Namak source came close to hand-written AVX2. [Paired runner](control.py) · [432 raw samples](results/control.csv)

## Portable builds

![Median process times for nine portable builds](results/portable.svg)

The newline and word binaries have identical hashes across 0.39, 0.40 and 0.41 within each target. The prime executable is identical across all four releases. Treat differences between those identical programs as measurement noise. The optional 0.40 profile selector is excluded to avoid giving any entry training data. A later fix to its internal timer on main does not affect the benchmark, which uses a separate timer.

## Reproduce on Linux

Use a checkout of this benchmark commit. Extract or check out each earlier compiler separately. The commands assume a CPU supporting x86-64-v3, Python 3.12, the toolchains below, and a free logical CPU 4. Substitute another allowed CPU if necessary.

~~~sh
git worktree add --detach ../n38 7c9ee866fcdbeb321412e898412639bf5f693678
git worktree add --detach ../n39 a6bb352e13c8b31c356de76014418d57ed59b042
git worktree add --detach ../n40 4c70ad1695dc76ec27045a630f245b4a0ee302e5
taskset -c 4 python3 bench/cpu41/compare.py ../n38 ../n39 ../n40 --out my-results
python3 bench/cpu41/report.py my-results
taskset -c 4 python3 bench/cpu41/control.py my-results/control.csv
~~~

The 0.41 compiler is [734eec9](https://github.com/novatsingh/Namak/commit/734eec9530d4c0878f8d894cdf1e15124a2f5cf1). The baseline uses the [0.38 release](https://github.com/novatsingh/Namak/commit/96e82b3bd74c66aa9cf5fd7d9de93fed590bc127) compiler. Its later benchmark commit in the command above has identical compiler sources. The script takes all four example programs from this checkout, including the new delimiter example. No implementation receives profile training or input-specific build flags.

### Build settings

| Compiler | Portable | x86-64-v3 |
| --- | --- | --- |
| Namak 0.38–0.41, GCC 14.2 | --release --cpu portable | --release --cpu x86-64-v3 |
| [Rust 1.101.0](main.rs) | opt-level=3, target-cpu=x86-64 | opt-level=3, target-cpu=x86-64-v3 |
| [C++20, G++ 14.2](main.cpp) | -O3 -march=x86-64 | -O3 -march=x86-64-v3 |
| [Zig 0.14.1](main.zig) | ReleaseFast, baseline | ReleaseFast, x86_64_v3 |
| [Go 1.24.4](main.go) | GOAMD64=v1 | GOAMD64=v3 |
| [Blood 0.0.30](main.blood) | release, opt 3, BLOOD_CPU=generic | release, opt 3, BLOOD_CPU=x86-64-v3 |

Namak uses dynamic linking and one program per task. The other executables select a task at startup. The Go build disables cgo. The Go compiler used GOGC=25 and GOMEMLIMIT=96MiB during compilation only. The original metadata collector missed the Go executable size and hash because its output flag preceded the source. Those fields are blank for this run. The runner now records them. Blood uses Clang 19.1.7 and its offline SDK. Set BLOOD_CC if clang uses a versioned command. A target sets minimum CPU requirements. Libraries can still dispatch to other instructions at runtime. In particular, portable Namak 0.39 and later can use AVX-512BW on this host, while the fixed v3 builds use the AVX2 code path. No hand-tuned assembly was added to the comparison programs.

### What ran

- One shared Linux x86-64 host with AMD EPYC 9V74. The process affinity mask contains logical CPU 4 only. NAMAK_THREADS and GOMAXPROCS are 1. Frequency and host load were uncontrolled.
- The [generator](compare.py) recreates the previous 64 MiB files. The repeated input contains one 16-byte row copied 4,194,304 times. The varied input mixes letters, digits and six whitespace bytes with seed 380. The harness verifies both hashes against the 0.38 run. The delimiter fixture replaces lowercase a with commas in the varied file.
- [Newlines](../../examples/lines.namak) counts byte 10. [Words](../../examples/words.namak) also counts words and bytes, treating bytes 9–13 and 32 as whitespace. [Two counts](../../examples/delimiters.namak) reports commas then LF. Go uses two optimized bytes.Count calls and the other reference implementations use a single loop. [Primes](../../examples/primes.namak) uses trial division below 200,000, stopping at the first divisor or when d exceeds n/d.
- Files are mapped read-only with a warm page cache. The [timer](../measure.c) includes process startup, mapping, execution, printing and exit. File generation, compilation, warm-ups and checking results are excluded. RSS includes mapped pages. Binary sizes include different runtime and linking choices.
- Each build first passes short byte and prime cases. Every timed output and warm-up is checked against independent counts. For each target and case, the runner rotates all nine entries, reverses the order midway and alternates which target runs first. After two warm-ups it collects 18 recorded samples per cell. Each implementation appears twice at every position.
- Run the [report script](report.py) on the [results directory](results/) to verify round coverage and regenerate the charts and summary. Timings describe these particular implementations. The workload set is small and synthetic. Use the quartiles when comparing close medians.

[Raw times and RSS](results/samples.csv) · [Quartiles, memory and sizes](results/summary.csv) · [Inputs, tool versions and executable hashes](results/metadata.json) · [Runner](compare.py)
