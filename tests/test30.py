"""Check task lifetimes and repeat concurrent results under different schedules."""
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import namak, ownership

def verify(body,reason='',helper='fn echo(s:str)->str{return s;}'):
    try:
        program=namak.Parser(helper+'fn main(){'+body+'}',checked=True).parse()
        ownership.check(program)
    except namak.Error as error:
        assert reason and reason in str(error),(body,error)
    else:
        assert not reason,body

start='let job=spawn(echo,"test");'
join='print(await_task(job));'
verify(start+join)
verify(start+'print(logit("s"));'+join,'exclusive effects',
       'fn echo(s:str)->str{return s;}fn logit(s:str)->str{write_text("log",s);return s;}')
verify(start+'if true {'+join+'}else{'+join+'}')
verify(start,'unjoined task')
verify(start+join+join,'unconsumed')
verify(start+'if true {'+join+'}','both branches')
verify(start+'for n in 0..2 {'+join+'}','loop must preserve')
verify(start+'let other=job;'+join,'cannot be copied')
verify(start+'if true || await_task(job)=="a" {}','short-circuit')
verify('print(await_task(12));','unconsumed')
verify('var task=spawn(echo,"a");','directly with let')
verify('print(await_task(spawn(echo,"a")));','unconsumed')
verify(start+join,'worker effect','fn write_log(s:str)->str{append_text("log",s);return s;}fn echo(s:str)->str{return write_log(s);}')
verify(start+join,'worker effect','fn echo(s:str)->str{print(s);return s;}')
verify(''.join(f'let t{i}=spawn(echo,"a");' for i in range(65)),'64 tasks')
verify('for n in 0..3 {'+start+join+'}')
verify('route("GET","/",echo);','worker effect','fn echo(s:str)->str{write_text("log",s);return s;}')

with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    def call(*args,**kw):
        return sp.check_output(args,timeout=35,**kw)
    cli=[sys.executable,root/'namak.py']
    src=d/'jobs.namak'
    code='fn worker(input:str)->str{let q=list_new();push(q,json_text(input));return as_str(item(q,0));}fn main(){'
    code+=''.join(f'let t{i}=spawn(worker,"{i}");' for i in range(64))
    code+=''.join(f'print(await_task(t{i}));' for i in reversed(range(64)))
    src.write_text(code+'}')
    expected=list(reversed(range(64)))
    app=d/'task.pyz'
    call(*cli,'build','--strict',src,'--app','-o',app)
    for run in range(8):
        args=[sys.executable,app] if run%2 else [*cli,'run','--strict',src]
        assert list(map(int,call(*args).split()))==expected
    if sys.platform=='linux':
        data=d/'rows'
        data.write_bytes(b'one two\n'*(1<<21))
        exe=d/'lines'
        call(*cli,'build','--strict','--allow','read',root/'examples/lines.namak','-o',exe)
        for limit in [1,2,4,8]:
            for run in range(3):
                assert int(call(exe,data,env=dict(os.environ,NAMAK_THREADS=str(limit))))==1<<21
print('Task ownership, worker effects, 512 task results and platform checks passed.')
