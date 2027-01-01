"""Signatures and reference implementation of the native file and CLI primitives."""
import os
import sys

U,D,M,S = 'u64','bytes','bytebuf','str'
SIG = dict(path_kind=((D,),U), exit_with=((U,),U), bytes_equal=((D,D),'bool'), cli_count=((),U), cli_arg=((U,),D), abort_with=((U,S),U),
           file_open=((D,),U), file_create=((D,),U), file_size=((U,),U),
           file_read=((U,M,U,U),U), file_write=((U,D),U), file_close=((U,),U),
           walk_open=((D,),U), walk_next=((U,M),U), walk_close=((U,),U),
           buf_view=((M,U,U),D), buf_move=((M,U,U,U),U), find_byte=((D,U,U),U))


SCAN_OPS = dict(load32le=((D,U),U), load64le=((D,U),U), prefix_len=((D,U,D,U,U),U),
               byte_mask=((D,U,U),U), trailing_zeros=((U,),U), popcount64=((U,),U))
SIG.update(SCAN_OPS)
BUFFER_OPS=dict(peek_bits=((D,U,U),U), buf_copy=((M,U,D,U,U),U), buf_repeat=((M,U,U,U),U))
SIG.update(BUFFER_OPS)


def walk(path, depth=0):
    if depth >= 128:
        raise ValueError('directory too deep')
    with os.scandir(path) as entries:
        for e in entries:
            if e.is_symlink() or (getattr(e.stat(follow_symlinks=False),'st_file_attributes',0) & 1024):
                continue
            if e.is_dir(follow_symlinks=False):
                yield from walk(e.path,depth+1)
            elif e.is_file(follow_symlinks=False):
                yield os.fsencode(e.path)


def call(vm, name, args):
    handles = vm.handles
    if name == 'cli_count':
        return len(vm.argv)
    i = args[0]
    if name == 'path_kind':
        p=os.fsdecode(bytes(i))
        if os.path.islink(p):return 3
        if os.path.isdir(p):return 2
        if os.path.isfile(p):return 1
        return 3 if os.path.exists(p) else 0
    if name == 'exit_with':
        if i>255:raise ValueError('bad exit code')
        raise SystemExit(i)
    if name == 'bytes_equal':return i==args[1]
    if name == 'cli_arg':
        if i >= len(vm.argv):
            raise ValueError('missing argument')
        return os.fsencode(vm.argv[i])
    if name == 'abort_with':
        if not 1 <= i <= 255:
            raise ValueError('bad exit code')
        print(args[1].decode(),file=sys.stderr)
        raise SystemExit(i)
    if name == 'peek_bits':
        data,offset,width=args
        if width>24:raise ValueError('lookahead exceeds 24 bits')
        at=offset//8
        word=int.from_bytes(data[at:at+4],'little')
        return (word>>(offset%8)) & ((1<<width)-1)
    if name == 'buf_copy':
        out,at,src,start,n=args
        if at+n>len(out) or start+n>len(src):raise ValueError('invalid copy range')
        out[at:at+n]=bytes(src[start:start+n])
        return n
    if name == 'buf_repeat':
        out,pos,distance,n=args
        if distance==0 or distance>pos or pos+n>len(out):raise ValueError('invalid repeat span')
        for j in range(pos,pos+n):out[j]=out[j-distance]
        return n
    if name == 'trailing_zeros':return (i&-i).bit_length()-1 if i else 64
    if name == 'popcount64':return i.bit_count()
    if name in ('load32le','load64le'):
        width=4 if name=='load32le' else 8
        at=args[1]
        if at+width>len(i):raise ValueError('invalid byte span')
        return int.from_bytes(i[at:at+width],'little')
    if name == 'prefix_len':
        a,x,b,y,n=args
        if x+n>len(a) or y+n>len(b):raise ValueError('invalid byte span')
        return next((j for j in range(n) if a[x+j]!=b[y+j]),n)
    if name == 'byte_mask':
        data,at,ch=args
        if at>len(data) or ch>255:raise ValueError('invalid byte mask')
        return sum(1<<j for j,c in enumerate(data[at:at+64]) if c==ch)
    if name == 'find_byte':
        d,start,ch = args
        if ch > 255 or start > len(d):
            raise ValueError('invalid byte search')
        return next((j for j in range(start,len(d)) if d[j]==ch),len(d))
    if name in ('buf_move','buf_view'):
        start,n = args[-2:]
        if start+n > len(i):
            raise ValueError('invalid byte span')
        if name == 'buf_view':
            return memoryview(i)[start:start+n]
        if args[1]+n > len(i):
            raise ValueError('invalid destination')
        i[args[1]:args[1]+n] = i[start:start+n]
        return n
    if name in ('file_open','file_create','walk_open'):
        if len(handles) >= 64:
            raise ValueError('handle limit')
        path = os.fsdecode(bytes(i))
        if name == 'walk_open':
            if not os.path.isdir(path) or os.path.islink(path):
                raise ValueError('invalid directory')
            f = walk(path)
        else:
            f = open(path,'xb' if name=='file_create' else 'rb')
        vm.serial += 1
        handles[vm.serial] = (name[:4],f)
        return vm.serial
    if i not in handles or handles[i][0] != name[:4]:
        raise ValueError('invalid handle')
    f = handles[i][1]
    if name.endswith('_close'):
        del handles[i]
        f.close()
        return 0
    if name == 'walk_next':
        p = next(f,b'')
        if len(p)>len(args[1]):
            raise ValueError('path too long')
        args[1][:len(p)] = p
        return len(p)
    if name == 'file_size':
        return os.fstat(f.fileno()).st_size
    if name == 'file_write':
        return f.write(args[1])
    _,b,off,n = args
    if off+n>len(b):
        raise ValueError('invalid read range')
    return f.readinto(memoryview(b)[off:off+n])
