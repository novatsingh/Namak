"""Build self-contained GitHub Pages assets from the checked-out compiler and speech examples."""
from pathlib import Path
from web_simd import build_dot
import hashlib,json,os,shutil,subprocess,sys,tarfile,tempfile,zipfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'compiler'))
out=Path(os.environ.get('SITE_OUT',root/'dist/lab'))
shutil.copytree(root/'lab/site',out,dirs_exist_ok=True)
py=out/'python'
py.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    archive=Path(tmp)/'py.tgz'
    if 'PYODIDE_ARCHIVE' in os.environ:archive=Path(os.environ['PYODIDE_ARCHIVE'])
    else:subprocess.run(['curl','-fsSL','--retry','3','https://registry.npmjs.org/pyodide/-/pyodide-0.27.7.tgz','-o',archive],check=True)
    if hashlib.sha256(archive.read_bytes()).hexdigest()!='89d5d952675eb08e11286e52c7238f1248ce71726e896db9703e73bef23dc343':raise ValueError('Pyodide archive mismatch')
    with tarfile.open(archive) as t:
        for name in ['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json','package.json']:
            (py/name).write_bytes(t.extractfile('package/'+name).read())
import services
base=root/'compiler'
with zipfile.ZipFile(out/'compiler.zip','w',zipfile.ZIP_DEFLATED) as z:
    for n in ['optimizer','streams','profiles','passes','apps','web','ownership','tasks','policy','native32','num33','parallel34','generic36']:
        z.write(base/(n+'.py'),n+'.py')
    z.writestr('services.py','SIG='+repr(services.SIG))
    z.writestr('namak.py',(base/'namak.py').read_text().split('class Interpreter:')[0])
    z.write(root/'LICENSE','LICENSE')
# Reuse the official Wasm imports with worker-only console output.
host=(base/'web.js').read_text().replace('__LITERALS__','self.program.literals').replace('"__BINARY__"','self.program.bytes')
host=host[:host.index('  function output')] + """
  let log="";
  function output(text){
    if(log.length+text.length>32768)throw Error("Too much output");
    log+=text+"\\n";
  }
  function fail(e){postMessage({error:String(e)});}
""" +host[host.index('  let api;'):]
host=host.replace("    run('main');","    api.main(); postMessage({log});")
(out/'runtime.js').write_text(host)
samples=out/'samples'
samples.mkdir(exist_ok=True)
for kind in ('namaktts','namakasr'):
    project=Path(os.environ.get(kind.upper()+'_DIR',root.parent/kind))
    if kind=='namaktts':
        version=(project/'VERSION').read_text().strip()
        if version!='0.8.1':raise ValueError('Use the NamakTTS 0.8.1 checkout')
        prompts=[p.strip() for p in (project/'tests/21.txt').read_text().splitlines() if p.strip()]
        if len(prompts)!=21 or max(map(len,prompts))>240:raise ValueError('Invalid voice test scripts')
        voice={'version':version,'prompts':prompts,'announcement':(project/'examples/hello.txt').read_text().strip()}
        script=out/'app.js'
        script.write_text(script.read_text().replace('__VOICE_DATA__',json.dumps(voice)))
        dest=samples/version
        dest.mkdir(exist_ok=True)
        sums={p:h for h,p in (line.split() for line in (project/'SHA256SUMS').read_text().splitlines())}
        for style in 'hello calm happy serious excited sad angry afraid disgusted'.split():
            name=f'examples/{style}.wav'
            data=(project/name).read_bytes()
            if hashlib.sha256(data).hexdigest()!=sums[name]:raise ValueError('Bad sample '+name)
            (dest/(style+'.wav')).write_bytes(data)
    else:
        if (project/'VERSION').read_text().strip()!='2.4.1':raise ValueError('Use the NamakASR 2.4.1 checkout')
        train=(project/'examples/train.wav').read_bytes()
        if hashlib.sha256(train).hexdigest()+'  examples/train.wav' not in (project/'SHA256SUMS').read_text().splitlines():
            raise ValueError('Bad transcription sample')
        (samples/'train.wav').write_bytes(train)
        subprocess.run([sys.executable,'model.py'],cwd=project,check=True)
        subprocess.run([sys.executable,'native/web.py'],cwd=project,check=True)
        live=out/'live-2.4'
        live.mkdir(exist_ok=True)
        build_dot(project)
        shutil.copy(project/'build/web/dot.wasm',live/'dot.wasm')
        shutil.copy(project/'build/web/namakasr.wasm',live/'namakasr.wasm')
        shutil.copy(project/'models/namakssr-65m.q8',live/'english.q8')
        shutil.copy(project/'licenses/SpeedASR.txt',live)
        shutil.copy(project/'LICENSES.txt',live)
    for name in ['LICENSE','NOTICE']:shutil.copy(project/name,out/(kind+'-'+name+'.txt'))
for name in ['hello','lines']:
    shutil.copy(root/f'examples/{name}.namak',out/(name+'.namak'))
if (out/'folio'/'app.wasm').exists():shutil.rmtree(out/'folio')
subprocess.run([sys.executable,root/'namak.py','build',root/'examples/ui/folio.namak','--strict','--allow','storage','--web','-o',out/'folio'],check=True)
shutil.copy(root/'LICENSE',out/'LICENSE.txt')
print('Built',out)
