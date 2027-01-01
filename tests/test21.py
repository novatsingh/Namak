"""Exercise a real loopback service, its packaged client and a durable database."""
from pathlib import Path
import json, sys, tempfile, subprocess as sp, urllib.request as http
from urllib.error import HTTPError
from contextlib import contextmanager

root=Path(__file__).resolve().parents[1]
cli=[sys.executable,root/'namak.py']

@contextmanager
def server(directory,*command):
    proc=sp.Popen(command,cwd=directory,stdout=sp.PIPE,encoding='utf8')
    try:
        url=proc.stdout.readline().strip()
        assert url.startswith('http://127.0.0.1:'),url
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        proc.stdout.close()

def main():
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        def run(*args,ok=True):
            p=sp.run(args,cwd=d,capture_output=True,encoding='utf8',timeout=20)
            assert (p.returncode==0)==ok and 'Traceback' not in p.stderr,p.stderr
            return p.stdout
        for name in ('client','notes'):
            run(*cli,'build',root/'examples'/(name+'.namak'),'--app','-o',d/(name+'.pyz'))
        note="नमक '); DROP TABLE notes; --"
        rows=[dict(id=1,body=note)]
        with server(d,sys.executable,d/'notes.pyz','0') as url:
            replies=run(sys.executable,d/'client.pyz',url,note).splitlines()
            assert list(map(json.loads,replies))==[rows,rows]
            for path,headers,status in [('/invalid',{},404),('/api/notes',{'Origin':'https://other.example'},403)]:
                try:http.urlopen(http.Request(url+path,b'bad',headers),timeout=5)
                except HTTPError as e:assert e.code==status
                else:raise AssertionError('request should fail')
        with server(d,*cli,'run',root/'examples/notes.namak','0') as url:
            assert json.load(http.urlopen(url+'/api/notes',timeout=5))==rows
        f=d/'bad.namak'
        for stmt in ['print(http_get("file:///test"));','print(await_task(1));',
                     'route("GET","/x",missing);','sql_query("test.db","SELECT ?",list_new());']:
            f.write_text('fn main(){'+stmt+'}')
            run(*cli,'run',f,ok=False)
    print('HTTP, concurrent tasks, parameter binding, persistence and error handling passed.')

if __name__=='__main__':main()
