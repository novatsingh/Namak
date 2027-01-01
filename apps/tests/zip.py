from pathlib import Path
import subprocess as sp,hashlib,os,io,random,zipfile,sys,tempfile
exe=Path(sys.argv[1]).resolve()
randomizer=random.Random(3102)
def call(p,*args,reject=False,cmd=exe):
    z=sp.run([cmd,p,*map(str,args)],capture_output=True,timeout=70)
    assert z.returncode>=0 and (z.returncode!=0)==reject and b'Sanitizer' not in z.stderr and b'runtime error:' not in z.stderr,(args,z.returncode,z.stderr[:600])
    return z.stdout
sha=lambda b:hashlib.sha256(b).digest()
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    raw=d/'input';arc=d/'archive.zip';name=d/'name';name.write_text('नमक.bin',encoding='utf-8')
    fixtures=[b'',b'x',b'\0\0',b'x\n\r\x1a',bytes(range(256))*4,'कम्प्रेस ⚡🙌'.encode()*128,b'x'*262145,randomizer.randbytes(65537),randomizer.randbytes(32768)*5]
    fixtures+=[bytes(randomizer.randrange(2+i%13) for j in range(i)) for i in [3,5,24,25,257,258,259,272,273,274,2047,2048,2049,16383,16384,16385,65535,65536,131071,131072,131073]]
    for m in range(8):
        for v in fixtures:
            raw.write_bytes(v)
            a=call(raw,m);arc.write_bytes(a)
            with zipfile.ZipFile(arc) as z:
                assert sha(z.read('data.bin'))==sha(v)
            assert call(arc,8)==b''
            assert sha(call(arc,9))==sha(v)
        a=call(raw,m+10,name)
        with zipfile.ZipFile(io.BytesIO(a)) as z:assert z.read('नमक.bin')==v
        print('mode',m,'OK',len(fixtures),'round trips, named ZIP',flush=True)
    with zipfile.ZipFile(arc,'w') as z:
        for i,k in enumerate([zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED,zipfile.ZIP_LZMA]):
            z.writestr(str(i),fixtures[-1-i],compress_type=k)
    call(arc,8);call(arc,9,reject=True)
    for i in range(3):assert call(arc,19,i)==fixtures[-1-i]
    call(arc,19,3,reject=True)
    print('External multi-member ZIP and indexed extraction OK')
    for text in ['../a','bad\\filename','drive:x','','ab\0c','..','/abs']:
        name.write_text(text);call(raw,11,name,reject=True)
    for m in [0,5,6,7]:
        a=call(raw,m)
        for cut in [0,1,21,35,len(a)//2,len(a)-1]:
            arc.write_bytes(a[:cut]);call(arc,8,reject=True)
        for offset in [0,6,14 if m==6 else 40,47 if m in (5,7) else 38,len(a)-7]:
            damaged=bytearray(a);damaged[offset]^=1
            arc.write_bytes(damaged);call(arc,8,reject=True)
        for offset in [len(a)-22-54+16,len(a)-22-54+24]:
            damaged=bytearray(a);damaged[offset]^=1
            arc.write_bytes(damaged);call(arc,8,reject=True)
    print('Invalid names, corrupt members, CRC and length mismatches, truncations rejected')
    print('PASS')
