"""Check compiled SM89 byte count on device zero. Requires 64-bit NVIDIA driver."""
import ctypes as c,sys,time,statistics
from pathlib import Path
try:lib=c.WinDLL('nvcuda.dll') if sys.platform=='win32' else c.CDLL('libcuda.so.1')
except OSError:sys.exit('NVIDIA CUDA driver not found. No GPU results generated.')
def call(name,*args):
    rc=getattr(lib,name)(*args)
    if rc:raise SystemExit(f'{name} returned CUDA status {rc}')
ptr=c.c_void_p
ref=c.byref
call('cuInit',0)
dev=c.c_int()
call('cuDeviceGet',ref(dev),0)
name=c.create_string_buffer(256)
call('cuDeviceGetName',name,256,dev)
print('Device',name.value.decode())
ctx=ptr()
call('cuDevicePrimaryCtxRetain',ref(ctx),dev)
call('cuCtxSetCurrent',ctx)
mod=ptr();fn=ptr()
image=(Path(__file__).parent/'count.cubin').read_bytes()
call('cuModuleLoadData',ref(mod),c.c_char_p(image))
call('cuModuleGetFunction',ref(fn),mod,b'namak_count')
raw=(bytes(range(256))*32768)+b'\nabc\n'
n=c.c_uint64(len(raw))
out=(c.c_uint64*(128*128))()
a=ptr();dest=ptr()
call('cuMemAlloc_v2',ref(a),c.c_size_t(n.value))
call('cuMemAlloc_v2',ref(dest),c.c_size_t(c.sizeof(out)))
args=(ptr*3)(*[c.addressof(x) for x in (a,n,dest)])
times=[]
for i in range(12):
    t=time.perf_counter_ns()
    call('cuMemcpyHtoD_v2',a,c.c_char_p(raw),c.c_size_t(n.value))
    call('cuLaunchKernel',fn,128,1,1,128,1,1,0,None,args,None)
    call('cuMemcpyDtoH_v2',out,dest,c.c_size_t(c.sizeof(out)))
    answer=sum(out)
    elapsed=(time.perf_counter_ns()-t)/1e6
    if answer!=raw.count(b'\n'):sys.exit('Output mismatch')
    if i>=2:times.append(elapsed)
call('cuMemFree_v2',a);call('cuMemFree_v2',dest)
call('cuModuleUnload',mod)
call('cuDevicePrimaryCtxRelease_v2',dev)
print('PASS',answer,'newlines. Median ms including transfers and Python final reduction',statistics.median(times))
