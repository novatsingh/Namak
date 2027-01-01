# NamakZip and NamakSearch 0.3.0

Both executables build directly from one Namak source file each. The compiler emits C11 and links the Namak runtime. Neither application uses a handwritten C host, a shell launcher, Python at runtime or a third-party compression or search library.

From the repository root on Linux with Python 3.11+ and GCC, run the following commands.

```sh
python3 namak.py build --release --cpu portable --cc gcc --link dynamic apps/namakzip.namak -o namakzip
python3 namak.py build --release --cpu portable --cc gcc --link dynamic apps/namaksearch.namak -o namaksearch
./namakzip README.md 0 > example.zip
./namakzip example.zip 8
./namakzip example.zip 9 > restored.md
cmp README.md restored.md
./namaksearch -n Namak README.md
./namaksearch -r -c -E 'fn (main|work)' examples
```

To enable strict checks add `--strict --allow read` to either build. For binary redirection on Windows use cmd.exe, including from older PowerShell versions via `cmd /c "namakzip.exe input.bin 0 > output.zip"`. Always use a fresh output path distinct from the input. Redirection truncates an existing destination before launching the program.

## NamakZip

The interface is `namakzip INPUT MODE [NAMEFILE or INDEX]`. Standard output contains only binary data. Check the exit status and discard any partial output on failure. Mode 8 is a test with no output. Verify the archive before extracting.

| Mode | Action |
| --- | --- |
| 0, 1, 2, 3, 4 | Streaming DEFLATE with automatic, turbo, balanced, ultra or eco settings |
| 5, 7 | ZIP-LZMA max or dense using mapped input |
| 6 | Store using mapped input |
| 8, 9 | Test all members or extract a single-member archive |
| 10–17 | Add 10 to a creation mode and pass a file containing the UTF-8 leaf name |
| 19 | Extract a zero-based member index to stdout |

Creation writes one ZIP32 member named `data.bin` unless given a name file. The program limits inputs for creation and individual restored members to 512 MiB, with 2 GiB total uncompressed data per archive. Extraction maps the archive and checks CRC. The DEFLATE encoder streams its input and retains up to 32 KiB of history. LZMA, store and extraction still use mappings. No encryption, ZIP64 or extraction to archive-supplied paths. Use stable inputs.

## NamakSearch

Use `namaksearch [-r] [-c|-n|-q] [-F|-E] [--] PATTERN PATH`. Literal byte search is the default. With `-E`, a line-based regex engine supports groups, alternatives, anchors, repetition and character classes. Matching is case sensitive. Empty and multiline queries are rejected. Use `--` before a pattern starting with a dash. Counts include each matching line once. Quiet mode writes nothing. Exit 0 means a match, 1 means no match and 2 indicates a usage error. Low-level I/O failures can also return 1 with a diagnostic on stderr.

Single files use a mapping. Recursive scans skip links and load one regular file at a time into a reusable buffer, up to 256 MiB per file. Output order follows directory enumeration. Large literal counts use independent line-aligned partitions. Set `NAMAK_THREADS=1` for single-worker runs. The earlier query-file and numeric mode protocol remains available for benchmarks and existing integrations. That protocol keeps the original status and output conventions.

## Regression checks

Run `python3 apps/tests/zip.py ./namakzip` and `python3 apps/tests/search.py ./namaksearch` from the project root on Linux. The search suite creates a temporary symlink loop. The ZIP suite includes independent Python decoding and corrupted input checks.
