let py;
async function prepare(){
  importScripts('python/pyodide.js');
  py=await loadPyodide({indexURL:new URL('python/',location.href).href});
  const source=await fetch('compiler.zip');
  if(!source.ok)throw Error('Compiler unavailable');
  py.unpackArchive(await source.arrayBuffer(),'zip');
  py.runPython(`
import namak,web,base64,json,ownership,policy
def compile_program(s):
    program=namak.Parser(s,checked=True).parse()
    ownership.check(program)
    policy.review(program,set())
    if getattr(program,"browser",False) or getattr(program,"ui",False):
        raise ValueError("Use console programs here. For UI projects, see the UI guide.")
    module=web.Module(program)
    data=module.binary()
    return json.dumps(dict(bytes=base64.b64encode(data).decode(),literals=list(module.pool)))
`);
  postMessage({ready:true});
}
onmessage=async({data})=>{
  try {
    if(!py)await prepare();
    py.globals.set('source_text',data);
    self.program=JSON.parse(py.runPython('compile_program(source_text)'));
    const bytes=atob(self.program.bytes).length;
    postMessage({size:bytes});
    importScripts('runtime.js');
  }catch(e){ postMessage({error:String(e).trim().split('\n').pop().replace(/^namak.Error: /,'')}) }
};
