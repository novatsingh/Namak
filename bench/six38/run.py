"""Run on Linux x86-64 under taskset. Write JSON to stdout only on success."""
import hashlib
import json
import os
import platform
import random
import re
import statistics
import subprocess as sp
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LANGS = ["Namak", "Rust", "C++", "Zig", "Go", "Blood"]
ROUNDS = 24
WARM = 2
SIZE = 64 * 1024 * 1024


def build(d):
    # Blood reads its package from the working directory.
    for name in ("package.blood", "main.blood"):
        (d / name).write_bytes((HERE / name).read_bytes())
    commands = [
        ["gcc", "-O2", HERE.parent / "measure.c", "-o", "measure"],
        ["rustc", "--edition=2021", "-C", "opt-level=3", "-C", "target-cpu=x86-64",
         HERE.parent / "reference.rs", "-o", "Rust"],
        ["g++", "-O3", "-std=c++20", "-march=x86-64", HERE / "main.cpp", "-o", "C++"],
        ["zig", "build-exe", HERE / "main.zig", "-O", "ReleaseFast", "-mcpu=baseline",
         "-femit-bin=Zig"],
        ["go", "build", "-o", "Go", HERE / "main.go"],
        ["blood", "build", "main.blood", "--release", "--opt", "3", "--offline", "-o", "Blood"],
    ]
    for task in ("lines", "words", "primes"):
        commands.append([sys.executable, ROOT / "namak.py", "build", ROOT / "examples" / (task + ".namak"),
                         "--release", "--cpu", "portable", "--cc", "gcc", "--link", "dynamic",
                         "-o", "Namak-" + task])
    for command in commands:
        sp.run(command, cwd=d, check=True, stdout=sys.stderr)


def expected(data):
    # bytes.split() treats precisely bytes 9 through 13 and 32 as whitespace.
    return [data.count(b"\n"), len(data.split()), len(data)]


def fixtures(d):
    regular = b"alpha beta 1234\n" * (SIZE // 16)
    # Each block starts and ends in whitespace. Compute the oracle per block.
    rng = random.Random(380)
    alphabet = b"abcdefghijklmnopqrstuvwxyz0123456789      \n\n\t\r\v\f"
    table = bytes(alphabet[i % len(alphabet)] for i in range(256))
    for kind in ("regular", "varied"):
        path = d / kind
        counts = [0, 0, 0]
        with path.open("wb") as f:
            for start in range(0, SIZE, 1 << 20):
                if kind == "regular":
                    block = regular[start:start + (1 << 20)]
                else:
                    block = b" " + rng.randbytes((1 << 20) - 2).translate(table) + b"\n"
                f.write(block)
                counts = [a+b for a, b in zip(counts, expected(block))]
        yield "lines-" + kind, path, counts[:1]
        yield "words-" + kind, path, counts
    yield "primes", "200000", [17984]


def sample(d, lang, task, arg, correct):
    cmd = [d / ("Namak-" + task)] if lang == "Namak" else [d / lang, task]
    raw = sp.check_output([d / "measure", *cmd, arg], timeout=20, text=True)
    *values, ms, rss = raw.split()
    if list(map(int, values)) != correct:
        raise ValueError((task, lang, values, correct))
    return float(ms), int(rss)


def check(d):
    for data in (b"\n", b"x", b"one two\r\nthree", b"\t  \v\f\r\n", bytes(range(256)),
                 b"ab \x00\xff\n" * 37 + b"tail"):
        path = d / "tiny"
        path.write_bytes(data)
        for lang in LANGS:
            for task, n in (("lines", 1), ("words", 3)):
                sample(d, lang, task, path, expected(data)[:n])
    for limit, count in [(0, 0), (2, 0), (3, 1), (10, 4), (1000, 168)]:
        for lang in LANGS:
            sample(d, lang, "primes", str(limit), [count])


def main():
    if sys.argv[1:] == ["--reverse"]:
        LANGS.reverse()
    elif sys.argv[1:]:
        sys.exit("Usage: run.py [--reverse]")
    cpus = sorted(os.sched_getaffinity(0))
    if len(cpus) != 1 or platform.machine() != "x86_64":
        sys.exit("Pin to one x86-64 Linux CPU with taskset -c N")
    os.environ.update(NAMAK_THREADS="1", GOMAXPROCS="1", GOAMD64="v1", CGO_ENABLED="0",
                      BLOOD_CPU="generic", BLOOD_JOBS="1")
    versions = {}
    for cmd in [[sys.executable, ROOT / "namak.py", "--version"], ["gcc", "--version"],
                ["g++", "--version"], ["rustc", "--version"], ["zig", "version"],
                ["go", "version"], ["blood", "--version"], [os.getenv("BLOOD_CC", "clang"), "--version"]]:
        key = "Namak" if len(cmd) == 3 else Path(cmd[0]).name
        versions[key] = sp.check_output(cmd, text=True).splitlines()[0]
    if versions["Namak"] != "Namak 0.38.0":
        sys.exit("This comparison requires Namak 0.38.0")
    info = dict(cpu=re.search(r"model name\s*:\s*(.+)", Path("/proc/cpuinfo").read_text())[1],
                logical_cpu=cpus[0], os=platform.system() + " " + platform.release(),
                python=platform.python_version(), versions=versions, order=LANGS,
                rounds=ROUNDS, warmups=WARM, results={})
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        build(d)
        check(d)
        for case, arg, correct in fixtures(d):
            task = case.split("-")[0]
            result = dict(expected=correct, samples={name: [] for name in LANGS})
            if isinstance(arg, Path):
                result.update(bytes=arg.stat().st_size, sha256=hashlib.sha256(arg.read_bytes()).hexdigest())
            else:
                result.update(limit=int(arg))
            for i in range(-WARM, ROUNDS):
                j = i % len(LANGS)
                for lang in LANGS[j:] + LANGS[:j]:
                    pair = sample(d, lang, task, arg, correct)
                    if i >= 0:
                        result["samples"][lang].append(pair)
            info["results"][case] = result
            print(case, {k: statistics.median(p[0] for p in v) for k, v in result["samples"].items()},
                  file=sys.stderr, flush=True)
    print(json.dumps(info, separators=(",", ":")))


if __name__ == "__main__":
    main()
