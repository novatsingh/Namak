"""Output equivalence and failure atomicity for opt-in profile selection."""
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
cli = [sys.executable, root / "namak.py", "build", "--release"]
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "counter"
    src = root / "examples/primes.namak"
    args = [*cli, src, "-o", out, "--train-arg", "100", "--train-arg", "1000"]
    sp.run([*args, "--cc", "gcc"], check=True)
    assert sp.check_output([out, "200000"]).strip() == b"17984"
    for options in (["--cc", "best"], ["--cc", "best", "--train-arg", "invalid"],
                    ["--strict", "--train-arg", "3"], ["--train", out],
                    ["--incremental", "--train-arg", "5"]):
        before = out.read_bytes()
        result = sp.run([*cli, src, "-o", out, *options], capture_output=True)
        assert result.returncode and b"Traceback" not in result.stderr, result
        assert before == out.read_bytes()
    failed = sp.run([*cli, src, "--cc", "gcc", "--train-arg", "invalid", "-o", out],
                    capture_output=True)
    assert failed.returncode and b"training failed" in failed.stderr, failed
    assert out.read_bytes() == before
    clang = shutil.which("clang-19") or shutil.which("clang")
    if clang:
        major = sp.check_output([clang, "-dumpversion"], text=True).split(".")[0]
        tool = shutil.which("llvm-profdata-" + major) or shutil.which("llvm-profdata")
        resource = Path(sp.check_output([clang, "-print-resource-dir"], text=True).strip())
        if tool and list(resource.rglob("libclang_rt.profile-x86_64.a")):
            result = sp.run([*args, "--cc", "best"], check=True, capture_output=True)
            plan = json.loads(result.stderr.splitlines()[-1])
            assert plan["training_inputs"] == 2 and len(plan["samples_ns"]) == 2
            assert all(len(v) == 6 for v in plan["samples_ns"].values())
            assert sp.check_output([out, "200000"]).strip() == b"17984"
            print("Two-compiler PGO selection passed")
        else:
            print("Skipped dual compiler check: missing LLVM training tools")
    else:
        print("Skipped dual compiler check: Clang unavailable")
print("Profile checks and output preservation passed")
