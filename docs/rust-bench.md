# Namak and Rust on the same CPU

Lower times are better. Each cell is the median of 24 measured processes, in milliseconds, including startup. Every program returned the expected output in every round.

| Program | 0.28 strict | 0.29 strict | 0.30 strict | 0.31 strict | Rust release | Rust checked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Count newlines | 17.808 | 17.657 | 17.517 | **17.635** | 31.613 | 36.061 |
| Count lines, words and bytes | 88.081 | 88.257 | 86.721 | **87.851** | 58.006 | 66.988 |
| Count primes below 200,000 | 16.489 | 16.482 | 16.622 | **16.487** | 26.632 | 26.649 |

The strict Namak versions generated identical `.text` sections for each workload. The same was true when comparing 0.28 and 0.31 in compatibility mode. The strict medians changed by less than 1% from 0.28 to 0.31. Treat small differences as noise. This measures native execution only. Compiler time, task scheduling and isolated startup are separate costs.

Namak 0.31 strict processed newlines at 1.79× the throughput of this Rust release implementation and finished the prime test in 62% of its time. The Rust program counted words at 1.51× Namak's throughput. These figures depend on the algorithms, implementations and machine.

[Raw runs, section hashes and sizes](rust-bench.json) · [Harness](../bench/compare_rust.py) · [Rust source](../bench/reference.rs) · [Namak lines](../examples/lines.namak) · [Words](../examples/words.namak) · [Primes](../examples/primes.namak)

## Method

- Linux x86-64, AMD EPYC 9V74, one logical CPU pinned with `taskset`. Python 3.12.16, GCC 14.2.0, rustc 1.101.0. Machine load and CPU frequency may vary.
- The harness rotates eight configurations across 24 rounds following two warm-ups each. This gives every configuration three turns in each position per workload. The same input stays in the filesystem cache. Builds and fixture creation are outside the timer.
- Both implementations map the same immutable 64 MiB regular file privately. The harness writes 4,194,304 copies of `alpha beta 1234` followed by LF. The reference uses a small unsafe Linux mapping wrapper and ordinary Rust iterators and loops. The harness must keep the input unchanged throughout. Word boundaries are bytes 9 through 13 and 32. Both prime programs use trial division and the same divisor bound.
- Namak uses `--release --cpu portable --link dynamic --cc gcc` with one thread. Strict builds check unsigned arithmetic and require explicit read permission on file workloads. The compiler can lower recognized operations to dedicated runtime routines. Rust uses `-C opt-level=3 -C target-cpu=x86-64`, with a second build enabling `-C overflow-checks=yes`. The two Rust modes run the same source.
- Only three small kernels are covered. Optimized libraries, streaming input, other distributions, mobile processors and application workloads may give different results. These measurements do not establish language-wide speed or safety.

## Reproduce

Extract the compiler archives for 0.28.0, 0.29.0 and 0.30.0 alongside 0.31.0. From the 0.31.0 folder on Linux x86-64, choose an available logical CPU and run with GCC, GNU binutils and Rust on your path.

```sh
taskset -c 4 python3 bench/compare_rust.py ../Namak-0.28.0 ../Namak-0.29.0 ../Namak-0.30.0 > results.json
python3 tests/rust_agreement.py
```

The second command checks 960 arithmetic outcomes against Rust checked operations, including overflows, in the interpreter and generated native binaries.
