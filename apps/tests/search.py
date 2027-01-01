"""Run literal and regex tests against Python oracles, plus native CLI checks."""
import random,subprocess,os,sys,tempfile,hashlib
from pathlib import Path
r=random.Random(310)
ns=str(Path(sys.argv[1]).resolve())
def cases():
    for d,k in [(b"",b"x"),(b"ab",b"abc"),(b"abc",b"abc"),(b"abc\n",b"abc"),(b"\n\na\n\n",b"a"),
                (b"xoxoxox\nxxoxo\n",b"oxo"),(b"aa\r\nb\r\naa",b"aa"),(b"--\n-a\n",b"-a"),
                (b"foo\nbar\n",b"oob"),("Gwalior\nनमक ⚡\n⚡".encode(),"⚡".encode()),
                (b"[]\n.*\n[.*]\n",b".*"), (b"aaaaaaa\naaa\n",b"aaaa")]:
        yield d,k
    W=1<<20
    for i in (-9,-7,-3,-1,0,1,11):
        for prefix in (b"",b"ABCDXYZ",b"ABCDXYZ\n"):
            yield prefix+b'z'*(W+i-len(prefix))+b'ABCDXYZ\nABCDXYZ',b'ABCDXYZ'
    yield b'a'+b'z'*(3*W)+b'a\na',b'a'
    yield (b"AB\n"*W)+b"AB",b'AB'
    yield b"x"*(W-1)+b"\nx\nx",b"x"
    yield b"a"*9000+b"\nxyz",b"a"*8999+b"x"
    for _ in range(225):
        charset=r.choice([b'abc',b'AAbbcdfghi0123456 ',b' abcdef0^?+.-x'])
        k=bytes(r.choices(charset,k=r.randrange(1,21)))
        d=b'\n'.join(bytes(r.choices(charset,k=r.randrange(0,125)))+(k*r.randrange(1,4) if r.random()<.22 else b'') for i in range(r.randrange(1,42)))
        yield d,k
runs=0
with tempfile.TemporaryDirectory() as temp:
    path=Path(temp)/'sample.txt'
    for j,(d,k) in enumerate(cases(),1):
        path.write_bytes(d)
        lines=[(i,s) for i,s in enumerate(d.split(b'\n'),1) if k in s]
        for mode in ['-c','-q','','-n']:
            if len(d)>100000 and mode in ('','-n'):continue
            expected=b''
            if mode=='-c' and lines: expected=str(len(lines)).encode()+b'\n'
            if mode in ('','-n'):
                expected=b''.join((str(i).encode()+b':' if mode else b'')+s+b'\n' for i,s in lines)
            query=Path(temp)/"query"
            query.write_bytes(k)
            args=[ns,query,str(['','-c','-n','-q'].index(mode)),path]
            p=subprocess.run(args,capture_output=True,check=True)
            if mode=='-q' and lines: expected=b'1\n'
            assert p.stdout==expected and not p.stderr,(j,k[:40],mode,p.stdout[:80],expected[:80])
            runs+=1
    print(j,"literal inputs,",runs,"native output checks passed")
    import re
    data=b'\nA\r\nAB\nab\nabcde\naab\nabc-123\nfoo\tQ7\nZ\nERROR\n' + b'\n'.join(bytes(r.choices(b' abcdeffABC0123456789_!.-\t',k=r.randrange(0,95))) for _ in range(80)) + b'\nlast123'
    path.write_bytes(data)
    patterns=[b'^$',b'abc',b'X+',b'(ab|abc)d',b'^(A|B)$',b'^A.\\r?$',b'\\d+',b'[a-zA-Z_][a-z0-9_]*',b'[-0-9]+',b'[^a-z]+',b'.*',b'(a?)*b',b'a{0}',b'(a|b)+c?',b'foo\\s+Q\\d',b'[\\W_]+',b'[^\\s]',b'\\.\\-?',b'^[0-9]{1,3}$',b'x{0,}',b'^(a|b)*$',b'a{2,}b',b'([a-z]+|foo[01])*(AB|c)$',b'(a+)+b',b'^.*(ab|cd).*$']
    for _ in range(165):
        atoms=[b'a',b'b',b'[a-c]',b'[^a-z]',b'\\d',b'\\W',b'.',b'\\S',b'[a-z0-9]']
        part=lambda: r.choice(atoms)+r.choice([b'',b'?',b'*',b'+',b'{2}',b'{1,3}',b'{0,2}'])
        patterns.append(r.choice([b'^',b''])+part()+b'('+part()+b'|'+part()+b')'+r.choice([b'',b'?'])+part()+r.choice([b'',b'$']))
    for k in patterns:
        query.write_bytes(k)
        rx=re.compile(k)
        matches=[(i,s) for i,s in enumerate(data.split(b'\n'),1) if rx.search(s)]
        for mode in range(4):
            out=subprocess.check_output([ns,query,str(4+mode),path])
            expected=b''
            if mode==1 and matches:expected=str(len(matches)).encode()+b'\n'
            if mode==3 and matches:expected=b'1\n'
            if mode in (0,2):expected=b''.join((str(i).encode()+b':' if mode==2 else b'')+s+b'\n' for i,s in matches)
            assert out==expected,(k,mode,out[:150],expected[:150])
    print(len(patterns),"regexes,",len(patterns)*4,"native output checks passed")
    invalid=[b'',b'[',b'[]',b'[^]',b'a**',b'\\',b'(',b'a|',b'|ab',b'abc)',b'\\1',b'a{99,4}',b'a{3',b'a{65536}',b'a{,}',b'\\b',b'[b-a]',b'a\nb',b'?',b'(?=aa)',b'a'*4097]
    for k in invalid:
        query.write_bytes(k)
        assert subprocess.check_output([ns,query,'5',path]).startswith(b'NamakSearch:'),k
    print(len(invalid),'invalid or unsupported expressions rejected')
    root=Path(temp)/'tree with space'
    root.mkdir()
    (root/'sub').mkdir()
    files=[]
    for i in range(142):
        f=(root/'sub' if i%2 else root)/f'file {i}.txt'
        f.write_bytes(b'foo\nERROR alpha\nERROR beta\n' if i%3 else b'nothing\n')
        if i%3:files.append(str(f).encode())
    (root/'loop').symlink_to(root,target_is_directory=True)
    for flags in [['-F','ERROR'],['-E','^ERR(OR|OR!)']]:
        out=subprocess.check_output([ns,'-r','-c',*flags,root])
        assert sorted(out.splitlines())==sorted(f+b':2' for f in files)
        out=subprocess.check_output([ns,'-r','-n',*flags,root])
        assert sorted(out.splitlines())==sorted(f+x for f in files for x in [b':2:ERROR alpha',b':3:ERROR beta'])
    for args,code in [(['-q','last',path],0),(['-q','MISSING',path],1),(['-E','(',path],2),(['x',root/'missing'],2),(['-r','foo123',root],1)]:
        p=subprocess.run([ns,*args],capture_output=True)
        assert p.returncode==code and p.stdout==b'',(args,p)
    print('4 directory checks passed on 142 files with a symlink cycle. 5 CLI status checks passed.')

    # Force partitions to intersect both a long line and a query.
    block=b'x'*(4*1024*1024-1)
    path.write_bytes(block+b'ERROR'+block+b'ERROR\n'+block+b'ERROR\nERROR')
    for limit in ('1','2','3','4'):
        env=dict(os.environ,NAMAK_THREADS=limit)
        assert subprocess.check_output([ns,'-c','ERROR',path],env=env)==b'3\n'
    print('Line partitions agree for 1–4 requested workers')
    # Query offsets straddle the 512 KiB reader boundary. Lines can be much
    # longer than that window and may contain more than one occurrence.
    W=524288
    for delta in (-5,-4,-3,-2,-1,0,1,2):
        for sep in (b'',b'\n',b'\r\n'):
            d=b'x'*(W+delta)+b'ERROR'+sep+b'z'*(3*W)+b'ERROR\nERRORERROR\nlast'
            path.write_bytes(d)
            expected=sum(b'ERROR' in s for s in d.split(b'\n'))
            assert int(subprocess.check_output([ns,'--stream','-c','ERROR',path]))==expected
    for data in (b'',b'\n',b'a'*W,b'Z'*W+b'\nZ\n',b'\n'+b'x'*(W-1)+b'Z'):
        path.write_bytes(data)
        hits=sum(b'Z' in s for s in data.split(b'\n'))
        p=subprocess.run([ns,'--stream','-c','Z',path],capture_output=True)
        assert p.returncode==(0 if hits else 1) and p.stdout==((str(hits)+'\n').encode() if hits else b'')
    out=subprocess.check_output([ns,'-r','--stream','-c','ERROR',root])
    assert sorted(out.splitlines())==sorted(f+b':2' for f in files)
    print('30 streaming count checks passed')
