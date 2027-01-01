# Namak 0.25 to 0.28

We measured five native builds on the same shared AMD EPYC 9V74 Linux x86-64 host with GCC 14.2 and Python 3.12.16. All binaries targeted a portable CPU and used dynamic linking. Every execution produced the expected output. Table values are median elapsed milliseconds including process startup. Lower is faster.

| Workload | 0.25 | 0.26 | 0.27 | 0.28 | 0.28 strict |
| --- | ---: | ---: | ---: | ---: | ---: |
| Count newlines in 64 MiB | 17.64 | 17.05 | 17.47 | 17.71 | 17.48 |
| Count words, lines and bytes in 64 MiB | 95.75 | 97.09 | 97.37 | 98.41 | 90.53 |
| Count primes below 200,000 | 17.30 | 17.15 | 17.08 | 17.18 | 17.25 |

[Raw times and executable section hashes](versions.json) · [Benchmark harness](../bench/versions.py)

The four standard builds produced byte-identical executable `.text` sections for each workload. Even identical code recorded different times. The 0.28 standard word-count median was 2.8% slower than 0.25 in this session. The strict median was 5.5% faster. These results cannot establish a speed difference across workloads or machines. Strict builds change arithmetic, compiler flags and code layout. In particular, the compiler can omit a check on a zero-initialized counter that increments at most once per iteration of a bounded loop. Other operations retain checks.

## Repeat the run

Use four clean source trees and run from the 0.28 checkout. The original run used logical CPU 4. Pick a logical CPU available to your process. Each case gets two warm-ups and 30 measured runs. The order rotates each round. At least 128 MiB of temporary space is recommended.

```sh
git worktree add --detach ../n25 v0.25.0
git worktree add --detach ../n26 v0.26.0
git worktree add --detach ../n27 v0.27.0
taskset -c 4 python3 bench/versions.py ../n25 ../n26 ../n27 . --rounds 30 > measured.json
```

The first two tests use 4,194,304 copies of the same 16-byte row. The last test expects 17,984 primes. The harness checks counts on every run. The earlier C and Python comparison in [lines.json](lines.json) used a different fixture and session. It is not the baseline for this table.

## Rust reference check

Run `python3 tests/rust_agreement.py` on Linux with rustc and GCC installed. The [Rust reference](../tests/reference.rs) evaluates checked addition, subtraction and multiplication over 64 combinations of boundary values and 256 deterministic generated pairs. The Namak interpreter and strict native build both matched the 960 expected outcomes with rustc 1.101.0. A Rust `None` corresponds to a Namak overflow diagnostic. Rust callers can recover using the returned option. Namak ends that execution.

This tests arithmetic agreement. It does not compare speed with Rust or prove general language safety. The compiler, native runtime, generated applications, FFI and OS isolation need their own review.
