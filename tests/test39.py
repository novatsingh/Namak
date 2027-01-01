"""Portable byte kernels must agree at vector and worker boundaries."""
import os
from pathlib import Path
import random
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
rng = random.Random(39)
with tempfile.TemporaryDirectory() as folder:
    d = Path(folder)
    path = d / "bytes"
    for name in ("lines", "words"):
        exe = d / name
        source = root / "examples" / (name + ".namak")
        cli = [sys.executable, root / "namak.py"]
        assert b"#define NAMAK_BYTE_KERNELS" in sp.check_output([*cli, "emit", source])
        sp.run([*cli, "build", source, "--cc", "gcc", "--cpu", "portable",
                "--link", "dynamic", "-o", exe], check=True)
        for n in (0, 1, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129, 8191, 8192, 8193, 8388629):
            data = rng.randbytes(n).translate(bytes(b"ab c\n\t\r\v\f\x00\xff"[i % 11] for i in range(256)))
            path.write_bytes(data)
            expected = [data.count(b"\n")]
            if name == "words":
                expected += [len(data.split()), n]
            for cap in ("auto", "scalar", "avx2"):
                env = dict(os.environ, NAMAK_THREADS="3", NAMAK_SIMD=cap)
                got = sp.check_output([exe, path], env=env)
                assert list(map(int, got.split())) == expected, (n, name, cap, got)
print("108 byte kernel checks passed")
