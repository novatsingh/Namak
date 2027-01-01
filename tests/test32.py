"""Each native primitive should have the same observable result under run and build."""
from pathlib import Path
import sys, subprocess as sp, tempfile

root = Path(__file__).resolve().parents[1]
cli = [sys.executable, root/'namak.py']


def both(tmp, source, args=(), status=0, expected=b'', flags=(), before=lambda:None):
    src = tmp/'case.namak'
    src.write_text(source,encoding='utf8')
    exe = tmp/('case.exe' if sys.platform=='win32' else 'case')
    sp.run([*cli,'build','--release','--link','dynamic',*flags,src,'-o',exe],check=True)
    for cmd in ([*cli,'run',*flags,src],[exe]):
        before()
        result = sp.run([*cmd,*args],capture_output=True,timeout=15)
        assert result.returncode==status and result.stdout==expected, result
        assert b'Traceback' not in result.stderr, result


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        t=Path(d)
        tree=t/'tree'
        (tree/'deep').mkdir(parents=True)
        data=tree/'deep'/'नमक.bin'
        data.write_bytes(b'\x00\xff\n\x1a'*20000)
        out=t/'new'
        both(t,(root/'examples/stream32.namak').read_text(),[data],expected=b'20000\n',
             flags=['--strict','--allow','read'])
        both(t,'''fn main(){
          let path=bytebuf(4096,0); let w=walk_open(cli_arg(0));
          let n=walk_next(w,path); let f=file_open(buf_view(path,0,n));
          let b=bytebuf(4,0); let size=file_read(f,b,0,4);
          print(file_size(f)); print(find_byte(buf_view(b,0,size),0,10));
          let moved=buf_move(b,1,0,3); let g=file_create(cli_arg(1));
          print(file_write(g,buf_view(b,0,4))); let x=file_close(f); let y=file_close(g);
          print(walk_next(w,path)); let z=walk_close(w); print(cli_count());
        }''',[tree,out],expected=b'80000\n2\n4\n0\n2\n',before=lambda:out.unlink(missing_ok=True))
        assert out.read_bytes()==b'\0\0\xff\n'
        both(t,'fn main(){let f=file_open(cli_arg(0));let c=file_close(f);print(file_size(f));}',[data],1)
        both(t,'fn main(){let e=abort_with(9,"invalid input");}',status=9)
        for src in ('let f=file_create(cli_arg(0));','let f=walk_open(cli_arg(0));',
                    'let b=bytebuf(2,0);let s=buf_view(b,0,2);drop(b);print(s[0]);'):
            (t/'bad.namak').write_text('fn main(){'+src+'}')
            result=sp.run([*cli,'check','--strict',t/'bad.namak'],capture_output=True)
            assert result.returncode==1 and b'Traceback' not in result.stderr,result
    print('0.32 native I/O passed')
