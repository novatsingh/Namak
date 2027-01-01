# Namak 0.37 versus 0.34 on the same machine

Measured on 1 January 2027 on Linux x86-64, AMD EPYC 9V74, GCC 14.2.0. The two application versions were rebuilt and run together. All results here use fresh measurements. Earlier benchmark runs used different schedules and are unsuitable for computing these percentages.

## NamakZip 0.4 versus 0.3

Default encoding was 21.8% faster and decoding was 21.3% faster. Turbo encoding was 40.2% faster and decoding was 27.5% faster. The median for each of the 12 files improved in both directions for both modes. ZIP length, archive SHA-256 and extracted data stayed identical for each file within each mode. There was no improvement in compression ratio.

| Mode | Compiler | ZIP bytes | Ratio | Encode MB/s | Decode MB/s | Encode peak KiB | Decode peak KiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 0.34 | 71,477,746 | 2.9651 | 39.866 | 177.712 | 3,200 | 20,364 |
| Default | 0.37 | 71,477,746 | 2.9651 | 48.554 | 215.633 | 3,200 | 20,364 |
| Turbo | 0.34 | 80,858,575 | 2.6211 | 102.074 | 149.468 | 1,664 | 22,320 |
| Turbo | 0.37 | 80,858,575 | 2.6211 | 143.118 | 190.537 | 1,664 | 22,320 |

Each mode processed 211,938,580 bytes from the 12 [pinned Silesia files](../native34/corpus.sha256). The timed set contains three rounds per mode, file and executable after one discarded warm-up. Each invocation created a separate ZIP or restored file. All 192 restores including warm-ups were checked against the input digest. Python zipfile independently decoded 48 warm-up archives. The reported rates are total input bytes divided by the sum of per-file median times, in decimal MB/s. Memory is the largest measured peak RSS. [Raw ZIP trials and hashes](zip.csv).

Changes include checked unaligned loads, bounded prefix comparisons, direct bit lookahead, overlapping expansion and reuse of the CRC routine over borrowed buffers. These changes were tested together. The data cannot isolate the benefit of any individual optimization.

## NamakSearch 0.4 versus 0.3

The new `--stream -c` option used a median peak RSS of 1,024 KiB for all five patterns, compared with roughly 49,700 KiB for a mapped scan. Streaming took longer in every case. The default remains mapped for ordinary single files. In the directory test both versions counted the same 271 matching paths among 10,000 small files. Time went from 33.996 to 31.750 ms with 768 KiB median peak RSS in both.

| Pattern | One CPU 0.34 | One CPU 0.37 | Four CPUs 0.34 | Four CPUs 0.37 | Stream 0.37, one CPU |
| --- | ---: | ---: | ---: | ---: | ---: |
| ERROR | 7.324 | 7.171 | 4.811 | 4.611 | 12.956 |
| INFO | 12.329 | 11.825 | 7.894 | 8.086 | 18.308 |
| NEEDLE_A | 5.807 | 6.396 | 4.170 | 4.453 | 10.322 |
| level=INFO | 13.383 | 13.850 | 7.529 | 6.337 | 18.607 |
| host=node-001 | 14.612 | 11.556 | 7.012 | 6.091 | 17.015 |

Times are median wall milliseconds from 15 measured runs per pattern on a 50,347,177-byte [generated log](../native34/corpus.py). The directory test used seven measured rounds. Each group discarded one warm-up. Patterns with regressions include NEEDLE_A at both thread counts. Output was verified against line-by-line counts or a sorted list of matching paths after every run. [Raw search trials](search.csv).

## What changed in the compiler

[0.35](https://github.com/novatsingh/Namak/commit/ee8d3b4bc8801429207cfa3cf3af88aec3dbd2a5) adds SIMD byte primitives. [0.36](https://github.com/novatsingh/Namak/commit/091f2791f72665d8ab29018f746b769af4f6cf43) adds generic functions. [0.37](https://github.com/novatsingh/Namak/commit/917c8f7dab4dd0fa9309703669b1722f74688db4) adds buffer expansion and bit lookahead. See the [language guide](../../docs/native-tools.md).

Rebuilding each original app unchanged with all four compilers produced [identical Linux binary digests](binaries.sha256) per app. The original search source on one CPU took 7.324, 7.965, 7.718 and 7.156 ms respectively for ERROR. That spread in identical controls shows why small differences should be treated cautiously. The performance gains required adapting the applications to the new operations. The benchmark does not compare third-party tools.

## Reproduce on Linux

Use Python 3.11+, gcc, taskset, GNU tar, a full Git checkout and a directory containing the uncompressed Silesia files. Run from the project root. Select CPU IDs allowed by your machine. The saved runs pinned single-process measurements to logical CPU 4 and parallel counts to 4–7. Each build used the portable CPU target, release optimization and dynamic linking. Process startup, reading and writing are included. The [standalone timer](../native34/time_exec.c) uses fork, exec and wait4. It is never linked into an application. Input and output were on memory-backed storage. CPU contention and cached reads can affect the results.

```sh
set -e
mkdir -p build/native37
git archive 3c7e1712aedea1276515957fe6e2ff8aeaccc65e | tar -x -C build/native37 --one-top-level=v34
git archive ee8d3b4bc8801429207cfa3cf3af88aec3dbd2a5 | tar -x -C build/native37 --one-top-level=v35
git archive 091f2791f72665d8ab29018f746b769af4f6cf43 | tar -x -C build/native37 --one-top-level=v36
python3 bench/native37/build.py build/native37/bin build/native37/v34 build/native37/v35 build/native37/v36 .
python3 bench/native37/zip.py build/native37/bin /path/to/silesia build/native37/zip.csv 4
python3 bench/native37/search.py build/native37/bin build/native37/search.csv 4 4-7
python3 bench/native37/summary.py build/native37
```

Run `python3 bench/native37/summary.py` without arguments to validate the recorded trials and recalculate the summary from this checkout.
