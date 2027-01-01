"""Build an optional dot-product variant alongside the release SIMD reactor."""
from pathlib import Path
import subprocess
import sys
import tempfile

def build_dot(project):
    # The model stores the sum of every output channel's signed weights.
    # Shift q from [-63,63] to [0,126] so signed and unsigned i7
    # implementations agree. Remove exactly 63 * sum(w) before scaling.
    # A pair cannot saturate an i16 accumulator (2*128*126 < 32768).
    text=(project/'native/projection.h').read_text()
    for old,new in [
        ('ADD(acc[r][j],DOT(tile[j],q))',
         'wasm_i32x4_relaxed_dot_i8x16_i7x16_add(tile[j],q,acc[r][j])'),
        ('bank[r][k]=(int8_t)nearbyintf(x[k]*inv);',
         'bank[r][k]=(int8_t)(63+(int)nearbyintf(x[k]*inv));'),
        ('sum[r][j]*(scale_w',
         '(sum[r][j]-63*((const int*)wt(a,m.sum))[col+j])*(scale_w')
    ]:
        if text.count(old)!=1:raise ValueError('Review projection layout before enabling SIMD dot products')
        text=text.replace(old,new)
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/'projection.h').write_text(text)
        subprocess.run([sys.executable,'-m','ziglang','cc','-target','wasm32-wasi',
            '-mexec-model=reactor','-msimd128','-mrelaxed-simd','-std=gnu11','-O3',
            '-ffast-math','-fno-strict-aliasing','-I'+tmp,'-Inative','-Ibuild/web',
            '-iquote','src','-Wl,-z,stack-size=4194304','-Wl,--strip-all',
            'native/engine.c','-o','build/web/dot.wasm'],cwd=project,check=True)
