# Native tools on one Linux machine

Namak 0.31.0 through 0.34.0, tested on 1 January 2027. The useful change in the ZIP encoder is bounded input memory. The largest search gain comes from removing the shell launcher and its per-batch temporary files. Recompiling unchanged applications produced byte-identical Linux binaries in all four compiler builds.

## NamakZip 0.2 versus 0.3

All 12 individual [Silesia files](corpus.sha256) total 211,938,580 bytes. Each mode produced the same archive length on every file before and after the rewrite. Verification covered 192 original-to-restored SHA-256 comparisons including warm-ups. Python zipfile also decoded every warm-up independently.

| Mode and build | Total ZIP bytes | Ratio | Compress MB/s | Extract MB/s | Maximum compression RSS | Maximum extraction RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default 0.31 | 71,477,746 | 2.9651 | 41.29 | 156.69 | 53,156 KiB | 20,492 KiB |
| Default 0.34 | 71,477,746 | 2.9651 | 41.17 | 175.27 | 3,200 KiB | 20,300 KiB |
| Turbo 0.31 | 80,858,575 | 2.6211 | 108.60 | 143.03 | 51,752 KiB | 22,448 KiB |
| Turbo 0.34 | 80,858,575 | 2.6211 | 108.10 | 161.69 | 1,664 KiB | 22,320 KiB |

Throughput divides original bytes by the sum of per-file median wall times, in decimal MB/s. Ratio divides input by ZIP size including headers. Peak RSS is the largest measured sample in each group. Default compression used 94% less peak RSS, extraction throughput increased 11.9%, and compression throughput changed by −0.3%. The small compression differences are within observed timing variation. Other modes were checked for correctness only. These results do not rank third-party compressors.

Default per-file medians. Times in milliseconds, memory in KiB.

| File | ZIP bytes | Encode 31 | Encode 34 | Decode 31 | Decode 34 | Encode RSS 31 | Encode RSS 34 |
|---|---:|---:|---:|---:|---:|---:|---:|
| dickens | 4087393 | 384.26 | 412.1 | 74.2 | 70.56 | 12984 | 3200 |
| mozilla | 19464438 | 1308.04 | 1364.68 | 359.61 | 321.78 | 53152 | 3200 |
| mr | 3791173 | 314.18 | 307.22 | 67.91 | 62.85 | 12688 | 3072 |
| nci | 4500507 | 166.52 | 150.89 | 120.12 | 111.31 | 35104 | 2432 |
| ooffice | 3138526 | 235.88 | 270.0 | 62.59 | 60.31 | 9100 | 3200 |
| osdb | 3778321 | 232.3 | 229.91 | 64.01 | 55.37 | 12980 | 3200 |
| reymont | 2005292 | 211.25 | 212.32 | 38.29 | 36.66 | 9608 | 3200 |
| samba | 5634680 | 431.96 | 401.25 | 120.62 | 107.16 | 24208 | 3200 |
| sao | 5408487 | 249.23 | 248.4 | 60.25 | 53.92 | 10148 | 3200 |
| webster | 12708657 | 1198.41 | 1151.41 | 275.72 | 230.62 | 43552 | 3200 |
| x-ray | 6048652 | 334.99 | 339.78 | 82.31 | 77.34 | 11324 | 3200 |
| xml | 911620 | 65.96 | 60.22 | 26.99 | 21.33 | 8212 | 3200 |

## NamakSearch 0.2 versus 0.3

Median time in milliseconds for counting matching lines in a 50,347,177-byte [generated log](corpus.py). Every result was compared with a line-by-line reference. The native columns use the same query-file protocol. CLI includes each version's normal argument handling. Only the last column uses more than one logical CPU.

| Pattern | CLI 0.31 | CLI 0.34 | Native 0.31 | Native 0.34 | Native 0.34, four CPUs |
| --- | ---: | ---: | ---: | ---: | ---: |
| ERROR | 14.075 | 7.849 | 7.505 | 7.899 | 5.423 |
| NEEDLE_A | 11.628 | 5.837 | 5.801 | 5.887 | 4.079 |
| INFO | 17.079 | 11.164 | 11.023 | 11.757 | 5.045 |

The single-core matcher regressed by 1.5–6.7% in this run. Startup and traversal improvements outweighed that cost for the CLI. The recursive test visited 10,000 files and verified all 271 matching paths and line counts after sorting. The old CLI took 389.483 ms and the new one took 31.223 ms, a 12.47× speedup. Tree RSS for a multi-process launcher is not a simultaneous sum of its children's footprints.

On a tiny cached file, 31 measured fresh processes per build took 0.655 ms median for the old native query-file interface and 0.664 ms for the new direct CLI. This includes fork, exec, argument parsing, the search and output. It measures warm filesystem startup. See [startup trials](startup.csv).

## Compiler controls and memory tradeoffs

The controls use unchanged [0.2 sources](baseline) in each build. Values are median milliseconds. The last two columns compare a mapped 64 KiB window loop in 0.31 with one reused 64 KiB read buffer from 0.32 on.

| Compiler | Turbo XML encode | XML decode | ERROR search | 128 MiB line count | Median peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.31 | 31.079 | 24.671 | 7.505 | 33.210 | 131,492 KiB |
| 0.32 | 32.487 | 30.674 | 7.934 | 38.940 | 640 KiB |
| 0.33 | 32.256 | 25.672 | 7.131 | 42.916 | 640 KiB |
| 0.34 | 34.935 | 30.547 | 7.365 | 41.059 | 640 KiB |

The [binary hashes](binaries.sha256) show why timing changes in the identical-source controls should be treated as measurement noise. The streaming implementation used less resident memory and took longer on the shared 128 MiB fixture. An additional sparse 1 GiB 0.34 test completed at 640 KiB median peak RSS. The initial 0.31 attempt returned no usable result at that size. The sparse file has a 1 MiB data prefix. This is a buffer-memory test and does not measure disk bandwidth.

## Reproduction

The machine reported AMD EPYC 9V74, Linux x86-64 and GCC 14.2.0. Native release builds used the portable CPU target and dynamic linking. The harness pins each invocation to logical CPU 4, except for the explicit parallel test on CPUs 4–7. It launches fresh processes with warm input caches and file-backed outputs on a memory filesystem. Trial order is randomized with a fixed seed. The shared environment permits scheduling noise. Peak resident memory includes mapped file pages, excludes kernel cache outside the process and is subject to kernel accounting granularity.

Each workload has one discarded warm-up. ZIP has three measured rounds per file. The unchanged XML control, directory and 128 MiB tests have five each. Single-file log searches have eleven. The sparse trial has three. [Raw results](results.csv) include wall time, CPU seconds, memory, CPU selection, input and output length. The small [external timer](time_exec.c) calls exec and wait4. It is independent of the apps.

Use a full checkout of this repository, Python 3.11+, GCC, taskset, Bash and the 12 uncompressed corpus files. Run from the root. Substitute local CPU IDs if needed. Existing result files are never overwritten.

```sh
mkdir -p build/native34
git archive v0.31.0 | tar -x -C build/native34 --one-top-level=v31
git archive b764563218d0a032d1c455c201bfa60ac7c1664f | tar -x -C build/native34 --one-top-level=v32
git archive c0628e6aacf53fc69a6b6260ca68fedbab75f403 | tar -x -C build/native34 --one-top-level=v33
python3 bench/native34/build.py build/native34/bin build/native34/v31 build/native34/v32 build/native34/v33 .
python3 bench/native34/measure.py build/native34/bin /path/to/silesia build/native34/rerun.csv 4 4-7
python3 bench/native34/summary.py build/native34/rerun.csv
python3 bench/native34/startup.py build/native34/bin build/native34/startup.csv 4
```

The saved build hashes describe the measured Linux binaries. Compiler, linker and system-library changes can alter hashes on a different machine.
