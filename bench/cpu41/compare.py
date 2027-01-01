"""Same-host execution tests. Run on one Linux x86-64-v3 logical CPU."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import re
import statistics
import subprocess as sp
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "six38"))
from run import expected

VERSIONS = ["0.38", "0.39", "0.40", "0.41"]
LANGS = VERSIONS + ["Rust", "C++", "Zig", "Go", "Blood"]
CASES = ["lines", "words", "primes", "delimiters"]
ROUNDS = 18


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def build(folder, roots, v3):
    arch = "x86-64-v3" if v3 else "x86-64"
    os.environ.update(GOAMD64="v3" if v3 else "v1", BLOOD_CPU=arch if v3 else "generic")
    for f in ("main.blood", "package.blood"):
        (folder / f).write_bytes((HERE / f).read_bytes())
    commands = [
        ["gcc", "-O2", HERE.parent / "measure.c", "-o", "measure"],
        ["rustc", "--edition=2021", "-C", "opt-level=3", "-C", "target-cpu="+arch,
         HERE / "main.rs", "-o", "Rust"],
        ["g++", "-O3", "-std=c++20", "-march="+arch, HERE / "main.cpp", "-o", "C++"],
        ["zig", "build-exe", HERE / "main.zig", "-O", "ReleaseFast",
         "-mcpu=x86_64_v3" if v3 else "-mcpu=baseline", "-femit-bin=Zig"],
        ["go", "build", "-o", "Go", HERE / "main.go"],
        ["blood", "build", "main.blood", "--offline", "--release", "--opt", "3", "-o", "Blood"],
    ]
    for version, root in zip(VERSIONS, roots):
        for task in CASES:
            commands.append([sys.executable, root / "namak.py", "build", ROOT / "examples" / (task+".namak"),
                             "--release", "--cpu", arch if v3 else "portable", "--cc", "gcc",
                             "--link", "dynamic", "-o", version+task])
    for cmd in commands:
        env = os.environ.copy()
        if cmd[0] == "go":
            env.update(GOMEMLIMIT="96MiB", GOGC="25")
        sp.run(cmd, cwd=folder, env=env, check=True, stdout=sys.stderr)
    binaries = [folder / cmd[cmd.index("-o")+1] for cmd in commands if "-o" in cmd] + [folder/"Zig"]
    return {p.name: [p.stat().st_size, digest(p)] for p in binaries}


def sample(folder, lang, task, arg, correct):
    cmd = [folder/(lang+task)] if lang in VERSIONS else [folder/lang, task]
    raw = sp.check_output([folder/"measure", *cmd, arg], text=True, timeout=30)
    *out, ms, rss = raw.split()
    if list(map(int, out)) != correct:
        raise ValueError((task, lang, correct, out))
    return float(ms), int(rss)


def checks(folder):
    path = folder/"tiny"
    for data in [b"\n", b"one,two\r\nthree", b"foo\t \v\f\r\n", bytes(range(256)), b",\x00\xff\n "*35+b"tail"]:
        path.write_bytes(data)
        words = expected(data)
        for name in LANGS:
            sample(folder, name, "lines", path, words[:1])
            sample(folder, name, "words", path, words)
            sample(folder, name, "delimiters", path, [data.count(b","), words[0]])
    for name in LANGS:
        for n, count in [(2,0), (3,1), (10,4), (1000,168)]:
            sample(folder, name, "primes", str(n), [count])


def inputs(folder):
    # Keep only one fixture resident at a time, including on a tmpfs.
    path = folder/"fixture"
    for kind in ("regular", "varied", "delimiters"):
        rng = random.Random(380)
        alphabet = b"abcdefghijklmnopqrstuvwxyz0123456789      \n\n\t\r\v\f"
        table = bytes(alphabet[i % len(alphabet)] for i in range(256))
        counts, commas = [0, 0, 0], 0
        with path.open("wb") as f:
            for _ in range(64):
                if kind == "regular":
                    block = b"alpha beta 1234\n" * (1 << 16)
                else:
                    block = b" " + rng.randbytes((1 << 20) - 2).translate(table) + b"\n"
                if kind == "delimiters":
                    block = block.replace(b"a", b",")
                f.write(block)
                counts = [x+y for x, y in zip(counts, expected(block))]
                commas += block.count(b",")
        if kind == "delimiters":
            yield kind, path, [commas,counts[0]]
        else:
            yield "lines-"+kind, path, counts[:1]
            yield "words-"+kind, path, counts
    yield "primes","200000",[17984]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", nargs=3, type=Path, help="0.38, 0.39, 0.40 source directories")
    parser.add_argument("--out", type=Path, required=True, help="new directory")
    args = parser.parse_args()
    cpu = sorted(os.sched_getaffinity(0))
    if len(cpu) != 1 or platform.machine() != "x86_64":
        parser.error("use taskset -c N on an x86-64-v3 system")
    roots = [p.resolve() for p in args.previous]+[ROOT]
    for v, root in zip(VERSIONS, roots):
        if sp.check_output([sys.executable, root/"namak.py", "--version"], text=True).strip() != "Namak "+v+".0":
            parser.error(f"expected Namak {v}.0 at {root}")
    os.environ.update(NAMAK_THREADS="1", GOMAXPROCS="1", CGO_ENABLED="0", BLOOD_JOBS="1")
    os.environ.pop("NAMAK_SIMD", None)
    tools = {c: sp.check_output([c, "version" if c in ("go","zig") else "--version"], text=True).splitlines()[0]
             for c in ["gcc", "g++", "rustc", "go", "zig", "blood"]}
    tools["Blood CC"] = sp.check_output([os.getenv("BLOOD_CC","clang"),"--version"], text=True).splitlines()[0]
    info = dict(cpu=re.search(r"model name\s*:\s*(.+)",Path("/proc/cpuinfo").read_text())[1],
                affinity=cpu, system=platform.system()+" "+platform.release(), python=platform.python_version(),
                versions=tools, rounds=ROUNDS, warmups=2, binaries={}, inputs={})
    args.out.mkdir()
    with tempfile.TemporaryDirectory() as tmp, (args.out/"samples.csv").open("x", newline="") as f:
        d = Path(tmp)
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["target","case","round","position","implementation","ms","peak_KiB"])
        targets = ["portable", "x86-64-v3"]
        for target in targets:
            folder = d/target
            folder.mkdir()
            info["binaries"][target] = build(folder, roots, target != "portable")
            checks(folder)
        original = json.loads((HERE.parent/"six38/results.json").read_text())["results"]
        for case, arg, correct in inputs(d):
            task = case.split("-")[0]
            spec = dict(expected=correct)
            if isinstance(arg, Path):
                spec.update(sha256=digest(arg), bytes=arg.stat().st_size)
                if case in original and original[case]["sha256"] != spec["sha256"]:
                    raise ValueError("fixture changed")
            else:
                spec.update(limit=int(arg))
            info["inputs"][case] = spec
            samples = {t:{k:[] for k in LANGS} for t in targets}
            for i in range(-2, ROUNDS):
                order = LANGS if i < len(LANGS) else LANGS[::-1]
                j = i % len(order)
                for target in (targets if i%2 else targets[::-1]):
                    folder = d/target
                    for pos, name in enumerate(order[j:]+order[:j]):
                        ms, rss = sample(folder, name, task, arg, correct)
                        if i >= 0:
                            writer.writerow([target,case,i,pos,name,ms,rss])
                            samples[target][name].append(ms)
                f.flush()
            for t in targets:
                print(t, case, {k:round(statistics.median(v),2) for k,v in samples[t].items()}, flush=True)
    (args.out/"metadata.json").write_text(json.dumps(info, indent=2)+"\n")


if __name__ == "__main__":
    main()
