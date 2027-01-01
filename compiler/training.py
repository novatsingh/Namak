"""Opt-in, local profile training. Only run trusted programs on trusted inputs."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess as sp
import sys
import tempfile
import time


def run_sample(exe, arg, env=None):
    # Hash after timing. A large stdout must not fill the compiler's heap.
    with tempfile.TemporaryFile(dir=exe.parent) as output:
        start = time.perf_counter_ns()
        try:
            # A pipe lets communicate() wait for EOF instead of waitpid's
            # exponential backoff. The latter can round a 17 ms job to 32 ms.
            child = sp.run([exe.resolve(), str(arg)], stdout=output, stderr=sp.PIPE,
                           env=env, timeout=60)
            if child.returncode:
                detail = child.stderr[-512:].decode("utf8", errors="replace").strip()
                raise ValueError(f"training failed ({child.returncode}): {detail}")
        except sp.TimeoutExpired:
            raise ValueError("training timed out") from None
        elapsed = time.perf_counter_ns() - start
        output.seek(0)
        return elapsed, hashlib.file_digest(output, "sha256").digest()


def profile_flags(cc, flags, src, exe, inputs):
    name = Path(cc).name
    if "clang" in name:
        version = sp.check_output([cc, "-dumpversion"], text=True).strip().split(".")[0]
        merge = shutil.which("llvm-profdata-" + version) or shutil.which("llvm-profdata")
        if not merge:
            raise ValueError("Clang training requires matching llvm-profdata")
        profile = exe.parent / "counts.profdata"
        generate = ["-fprofile-instr-generate"]
        use = ["-fprofile-instr-use=" + str(profile)]
    elif "gcc" in name:
        merge = None
        generate = ["-fprofile-generate", "-fprofile-update=atomic"]
        use = ["-fprofile-use", "-fprofile-correction", "-Werror=missing-profile"]
    else:
        raise ValueError("training requires GCC or Clang")
    sp.run([cc, *flags, *generate, src, "-lm", "-o", exe], check=True)
    outputs, raw = [], []
    for i, arg in enumerate(inputs):
        env = os.environ.copy()
        if merge:
            raw.append(exe.parent / f"{i}.profraw")
            env["LLVM_PROFILE_FILE"] = str(raw[-1].resolve())
        outputs.append(run_sample(exe, arg, env)[1])
    if merge:
        sp.run([merge, "merge", *raw, "-o", profile], check=True)
    return use, outputs


def select(ns, code):
    """Compare two trained compilers. Publish only a verified executable."""
    import profiles

    compilers = [shutil.which("gcc"), shutil.which("clang-19") or shutil.which("clang")]
    if not all(compilers):
        raise ValueError("--cc best requires both GCC and Clang")
    with tempfile.TemporaryDirectory(dir=ns.o.resolve().parent) as folder:
        programs, reference = {}, None
        for index, cc in enumerate(compilers):
            work = Path(folder) / str(index)
            work.mkdir()
            src, exe = work / "unit.c", work / "program"
            src.write_text(code, encoding="utf8")
            flags = profiles.tune(ns, cc, code) + ["-pthread"]
            if ns.cpu != "portable":
                flags.append("-march=" + ns.cpu)
            use, results = profile_flags(cc, flags, src, exe, ns.train)
            if reference is None:
                reference = results
            if results != reference:
                raise ValueError("training output mismatch between compilers")
            sp.run([cc, *flags, *use, src, "-lm", "-o", exe], check=True)
            programs[Path(cc).name] = exe

        timings = {name: [] for name in programs}
        names = list(programs)
        for i in range(-1, 6):
            for name in (names[::-1] if i % 2 else names):
                total = 0
                for arg, expected in zip(ns.train, reference):
                    elapsed, digest = run_sample(programs[name], arg)
                    if digest != expected:
                        raise ValueError("profiled output mismatch: " + name)
                    total += elapsed
                if i >= 0:
                    timings[name].append(total)
        medians = {key: statistics.median(values) for key, values in timings.items()}
        winner = names[1] if medians[names[1]] < 0.97 * medians[names[0]] else names[0]
        print(json.dumps(dict(selected=winner, median_ns=medians, samples_ns=timings,
                              cpu=ns.cpu, mode=ns.mode, training_inputs=len(ns.train))), file=sys.stderr)
        os.replace(programs[winner], ns.o)
