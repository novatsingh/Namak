"""Paired comparison with explicitly vectorized C++ on the same fixtures."""
import csv
import os
from pathlib import Path
import statistics as st
import subprocess as sp
import sys
import tempfile

import compare as bench


def main(out):
    if len(os.sched_getaffinity(0)) != 1:
        raise SystemExit('pin to a single x86-64-v3 logical CPU with taskset')
    os.environ.update(NAMAK_THREADS='1')
    os.environ.pop('NAMAK_SIMD', None)
    bench.LANGS = ['0.41', 'AVX2']
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        sp.run(['gcc', '-O2', bench.HERE.parent/'measure.c', '-o', folder/'measure'], check=True)
        sp.run(['g++', '-O3', '-std=c++20', '-march=x86-64-v3', bench.HERE/'avx2.cpp',
                '-o', folder/'AVX2'], check=True)
        for task in bench.CASES:
            sp.run([sys.executable, bench.ROOT/'namak.py', 'build', bench.ROOT/'examples'/(task+'.namak'),
                    '--release', '--cpu', 'x86-64-v3', '--cc', 'gcc', '--link', 'dynamic',
                    '-o', folder/('0.41'+task)], check=True)
        bench.checks(folder)
        with out.open('x', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(['case','round','position','implementation','ms','peak_KiB','binary_sha256'])
            for case, arg, correct in bench.inputs(folder):
                task = case.split('-')[0]
                times = {k: [] for k in bench.LANGS}
                hashes = {k: bench.digest(folder/(k+task if k == '0.41' else k)) for k in bench.LANGS}
                for i in range(-2, 36):
                    for pos, name in enumerate(bench.LANGS[::-1] if i % 2 else bench.LANGS):
                        ms, rss = bench.sample(folder, name, task, arg, correct)
                        if i >= 0:
                            writer.writerow([case, i, pos, name, ms, rss, hashes[name]])
                            times[name].append(ms)
                print(case, {k: st.median(v) for k, v in times.items()}, flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
