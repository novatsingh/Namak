// Regression test for the two in-browser CPU kernels using identical PCM.
const fs=require('node:fs'),assert=require('node:assert/strict');
const read=path=>fs.readFileSync('dist/lab/'+path);
const audio=read('samples/train.wav').subarray(44);
const weights=read('live-2.4/english.q8');
function replay(code){
  const wasi={random_get:(ptr,n)=>{
    require('node:crypto').randomFillSync(new Uint8Array(engine.memory.buffer,ptr,n));
    return 0;
  }};
  const engine=new WebAssembly.Instance(new WebAssembly.Module(code),{wasi_snapshot_preview1:wasi}).exports;
  engine._initialize();
  const base=engine.allocate();
  new Uint8Array(engine.memory.buffer,base,weights.length).set(weights);
  const ptr=engine.ready();
  const events=[];
  function processFrame(mode){
    const kind=engine.push(mode);
    if(!kind)return;
    const value=new Uint8Array(engine.memory.buffer,engine.transcript());
    const text=new TextDecoder().decode(value.subarray(0,value.indexOf(0)));
    events.push([engine.end_ms(),kind,text]);
  }
  for(let i=0;i<audio.length;i+=640){
    const input=new Uint8Array(engine.memory.buffer,ptr,640);
    input.fill(0);input.set(audio.subarray(i,i+640));
    processFrame(1);
  }
  processFrame(0);
  assert.equal(events.filter(e=>e[1]===2).map(e=>e[2]).join(' '),
    'The train leaves at seven in the morning. Please meet me at the station.');
  assert(events.some(e=>e[1]===1&&e[2].length>0));
  engine.reset();
  new Uint8Array(engine.memory.buffer,ptr,640).fill(0);
  for(let j=0;j<51;j++)if(engine.push(1))assert.equal(new Uint8Array(engine.memory.buffer,engine.transcript(),1)[0],0);
  return events;
}
const reference=replay(read('live-2.4/namakasr.wasm'));
const optimized=read('live-2.4/dot.wasm');
if(WebAssembly.validate(optimized)){
  assert.deepEqual(replay(optimized),reference);
  console.log('All',reference.length,'draft and final events match across both SIMD implementations.');
}else console.log('Standard SIMD passed. Optional dot-product instructions unavailable.');
