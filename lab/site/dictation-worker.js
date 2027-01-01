// A single on-device recognizer. Only the two static assets are fetched.
'use strict';
const digest='b68a86414a20c9c24d809efbc07c9afedf2da2daed280f99a903f99b90097728';
const size=69877120;
let engine,input;
async function asset(name){
  const response=await fetch('live-2.4/'+name);
  if(!response.ok)throw Error('The local speech files are unavailable. Please retry.');
  return response;
}
async function load(){
  const [dot,weights]=await Promise.all([asset('dot.wasm').then(r=>r.arrayBuffer()),asset('english.q8')]);
  const wasm=WebAssembly.validate(dot)?dot:await (await asset('namakasr.wasm')).arrayBuffer();
  const model=new Uint8Array(size);
  const reader=weights.body.getReader();
  let filled=0,tick=-1;
  for(;;){
    const {value,done}=await reader.read();
    if(done)break;
    if(filled+value.length>size)throw Error('Unexpected model size.');
    model.set(value,filled);filled+=value.length;
    const progress=Math.floor(100*filled/size);
    if(progress!==tick){tick=progress;postMessage({progress})}
  }
  const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',model));
  if(filled!==size||Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('')!==digest)
    throw Error('The model download failed its integrity check. Reload and try again.');
  const wasi={random_get:(p,n)=>{crypto.getRandomValues(new Uint8Array(engine.memory.buffer,p,n));return 0}};
  const {instance}=await WebAssembly.instantiate(wasm,{wasi_snapshot_preview1:wasi});
  engine=instance.exports;
  engine._initialize();
  const target=engine.allocate();
  new Uint8Array(engine.memory.buffer,target,size).set(model);
  input=engine.ready();
  // Touch the working memory and compile the hot path before opening a mic.
  // Discard this synthetic input. No transcript or audio is cached.
  const warm=new Int16Array(engine.memory.buffer,input,320);
  for(let i=0;i<warm.length;i++)warm[i]=(i%16-8)*64;
  for(let i=0;i<24;i++)engine.push(i===23?1:2);
  engine.reset();
}
function push(mode){
  const result=engine.push(mode);
  if(!result)return;
  const bytes=new Uint8Array(engine.memory.buffer,engine.transcript());
  const text=new TextDecoder().decode(bytes.subarray(0,bytes.indexOf(0)));
  postMessage({text,final:result===2,end:engine.end_ms()});
}
self.onmessage=async({data})=>{
  try{
    if(data.begin){
      if(!engine)await load();
      engine.reset();
      postMessage({ready:true});
    }else if(data.flush){
      push(0);
      engine.reset();
      postMessage({done:true});
    }else{
      for(let j=0;j<data.frames.length;j++){
        new Int16Array(engine.memory.buffer,input,320).set(data.frames[j]);
        // Catch up to the microphone before computing the next draft.
        // Silence and duration commits still run on every block.
        push(j===data.frames.length-1?1:2);
      }
      postMessage({ack:true});
    }
  }catch(e){
    postMessage({error:e instanceof WebAssembly.CompileError?'Please use a browser with WebAssembly SIMD support.':e.message});
  }
};
