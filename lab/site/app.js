'use strict';
const $=id=>document.getElementById(id);
const voiceData=__VOICE_DATA__;
const projects={
  code:{
    name:'Namak',version:'0.41.0',color:'#96efb9',title:'Code to <br>Wasm.',
    desc:'Edit a Namak program and run it in this browser. Change the loop limit to see the next Fibonacci number.',
    metric:'64 MiB, line by line.',
    scope:'Elapsed time and peak resident memory for a newline count. Nine warm-cache runs per tool on AMD EPYC 9V74. Namak maps the file. C and Python read chunks, using less memory.',
    bars:[['Namak · 66,000 KiB',12.39],['GCC C · 640 KiB',18.64],['CPython · 6,016 KiB',51.18]],unit:' ms',data:'lines.json',
    guide:'Start with a function.',
    help:'The playground compiles console programs with integers, strings, loops and JSON to WebAssembly. Download the compiler to work with local files, native apps or a web server.',
    links:{'Safety and permissions':'docs/safety.md','Language reference':'LANGUAGE.md','Build a web app':'docs/web.md','Build an Android APK':'docs/android.md','Share one UI across platforms':'docs/ui.md','Reproduce the line count':'bench/lines.py'}
  },
  voice:{
    name:'NamakTTS',version:voiceData.version,release:'0.8.2',color:'#ffb985',title:'Give text <br>a voice.',
    desc:'Try one of 21 test scripts or type your own English text. Choose from nine styles and save a 24 kHz WAV.',
    metric:'Warm synthesis on Linux.',
    scope:'NamakTTS 0.8.0 on AMD EPYC 9V74. The figures show audio seconds generated per second of processing. Each batch produces 131 seconds of speech from 21 prompts. Medians of seven rounds exclude startup and saving the file.',
    bars:[['One worker',1535.9],['Four workers',5103.1],['Nine workers',6651.8]],unit:'×',data:'throughput.json',
    guide:'Make a voice sample.',
    help:'Hear sample plays the train announcement. Generate WAV reads the current text. The server time includes startup. Total time also includes the queue and network. For private text, use a 0.8.1 offline app.',
    links:{'Choose your device':'README.md#make-a-recording','Evaluate the voice':'docs/quality.md','Benchmark the worker':'docs/testing.md','Build a native app':'native/README.md'}
  },
  listen:{
    name:'NamakASR',version:'2.4.1',release:'2.4.2',edition:' Live',color:'#cbbdff',title:'Speech <br>to text.',
    desc:'Speak in English and watch the transcript change as you talk. Underlined words are provisional. Pause or stop to finish a phrase.',
    metric:'Time to first draft.',
    scope:'Warm Linux replay of 40 clips also used to tune activity detection. The first word was correct in 21 drafts. See the separate 33-speaker check in the repository.',
    bars:[['From detected speech',256.8],['From recording start',530.5]],unit:' ms',data:'live24.json',
    guide:'Try live dictation.',
    help:'Use Live sample to hear a recorded example or Start live to use your microphone. Stop live finishes the last phrase. Live recognition runs locally. Recorded clips use the separate 2.3 Fast server after you press Transcribe.',
    links:{'Choose your device':'README.md#quick-start','Live input and latency tests':'docs/streaming.md','Inspect the model':'models/README.md','Build a native app':'docs/portable.md'}
  }
};
function render(){
  const key=location.hash.slice(1);
  if(!Object.hasOwn(projects,key)&&$('title').textContent)return;
  const mode=Object.hasOwn(projects,key)?key:'code',p=projects[mode];
  const repo='https://github.com/novatsingh/'+p.name;
  for(const k in projects)$(k+'panel').hidden=k!==mode;
  for(const el of document.querySelectorAll('.tools a')){
    if(el.hash==='#'+mode)el.setAttribute('aria-current','page');
    else el.removeAttribute('aria-current');
  }
  if(mode!=='listen')stopMic();
  for(const a of document.querySelectorAll('audio'))a.pause();
  document.documentElement.style.setProperty('--accent',p.color);
  document.title=p.name+' · Namak Lab';
  $('title').innerHTML=p.title;
  $('version').textContent=p.name+' / v'+p.version+(p.edition||'');
  $('desc').textContent=p.desc;
  $('source').href=repo;
  // The hosted engines and offline packages ship independently.
  $('download').href=repo+'/releases/'+(p.release?'tag/v'+p.release:'latest');
  $('download').textContent=p.release?'Apps v'+p.release+' ↗':'Downloads ↗';
  const downloads=$('downloads');
  downloads.replaceChildren();
  downloads.hidden=mode==='code';
  if(!downloads.hidden){
    const packages=[['Windows x64','Windows-x64.zip'],['Mac Universal','macOS-Universal.zip'],['Android APK','Android.apk']];
    if(mode==='listen')packages.push(['Linux x64','Linux-x64.tar.gz']);
    for(const [label,file] of packages){
      const a=document.createElement('a');
      a.href=repo+'/releases/download/v'+p.release+'/'+p.name+'-'+p.release+'-'+file;
      a.textContent=label+' ↓';
      downloads.append(a);
    }
  }
  $('measure').textContent=p.metric;
  $('scope').innerHTML=p.scope+' <a href="'+repo+'/blob/main/docs/'+p.data+'">Raw data ↗</a>';
  const peak=Math.max(...p.bars.map(b=>b[1]));
  $('plot').innerHTML=p.bars.map(([name,v],i)=>'<div class="row"><span>'+name+'</span><strong>'+v+p.unit+'</strong></div><div class="track"><div style="width:'+100*v/peak+'%;background:'+(i?'var(--ink)':'var(--accent)')+'"></div></div>').join('');
  $('guideTitle').textContent=p.guide;
  $('guideText').textContent=p.help;
  $('guidesList').innerHTML=Object.entries(p.links).map(([label,url])=>'<a href="'+repo+'/blob/main/'+url+'">'+label+' <span>↗</span></a>').join('');
  $('privacy').innerHTML=mode==='code'?'Strict mode · code runs locally. The first run downloads the compiler and runtime. Use wrapping_add, wrapping_sub or wrapping_mul for deliberate wraparound.':'Only '+(mode==='voice'?'Generate WAV sends your text':'Transcribe sends your audio')+' to our public <a target="_blank" rel="noopener" href="https://huggingface.co/spaces/novatsingh9/namak-lab">Hugging Face Space ↗</a>. Avoid sensitive content. The free server may take a minute to wake up.';
  $('blind').hidden=mode!=='voice';
  $('showcase').hidden=mode!=='code';
  $('motif').innerHTML=Array.from({length:64},(_,i)=>{
    const h=mode==='code'?6+((i^i>>2)%11)*9:6+96*Math.abs(Math.sin(i*.17)*Math.cos(i*(mode==='voice'?.42:.83)));
    return '<rect x="'+(i*6.2)+'" width="4" rx="2" y="'+(58-h/2)+'" height="'+h+'" fill="'+(i%9<3?p.color:'#254738')+'"/>';
  }).join('');
}
const examples=[
`fn main() {
    var a = 0;
    var b = 1;
    for i in 0..20 {
        let next = a + b;
        a = b; b = next;
    }
    print(a);
}`,
`fn main() {
    let places = split("Delhi,Gwalior,Goa", ",");
    print(size(places));
}`,
`fn main() {
    let text = "नमक";
    print(text);
    print(chars(text));
    print(len(text));
}`,
`fn main() {
    let row = json_parse("[2, 3, 5, 7]");
    print(json_stringify(row));
}`,
`fn main() {
    let stock = 12;
    let sold = 3;
    print(stock - sold);
    // Change sold to 13 to see the error.
}`];
const editor=$('editor');
const numbers=()=>$('numbers').textContent=editor.value.split('\n').map((_,i)=>i+1).join('\n');
editor.oninput=numbers;
editor.onscroll=()=>$('numbers').style.top=-editor.scrollTop+'px';
$('reset').onclick=$('example').onchange=()=>{
  editor.value=examples[$('example').selectedIndex];numbers();
  $('output').textContent='Run your program to see the output.';
  $('size').textContent='WebAssembly';
};
$('reset').click();
$('run').onclick=()=>{
  const worker=new Worker('worker.js');
  $('run').disabled=true;
  $('output').textContent='Loading compiler…';
  let timer=setTimeout(()=>finish('Download timed out. Check your connection and retry.'),90000);
  function finish(message){
    clearTimeout(timer);worker.terminate();
    $('output').textContent=message;
    $('run').disabled=false;
  }
  worker.onerror=e=>finish(e.message||'Could not start the compiler.');
  worker.onmessage=({data})=>{
    if(data.ready){
      $('output').textContent='Compiling…';clearTimeout(timer);
      timer=setTimeout(()=>finish('Stopped after 4 seconds.'),4000);
    }else if(data.size)$('size').textContent=data.size+' bytes · Wasm';
    else finish(data.error||data.log||'Finished without printing.');
  };
  worker.postMessage(editor.value);
};
async function call(name,data){
  const url='https://novatsingh9-namak-lab.hf.space/gradio_api/call/'+name;
  const ctrl=new AbortController(),signal=ctrl.signal;
  const timeout=setTimeout(()=>ctrl.abort(),95000);
  try{
    const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({data}),signal});
    if(!r.ok)throw Error();
    const result=await fetch(url+'/'+(await r.json()).event_id,{signal});
    if(!result.ok)throw Error();
    const m=(await result.text()).match(/event: complete\r?\ndata: (.+)/);
    if(!m)throw Error();
    return JSON.parse(m[1]);
  }catch{throw Error('No result from the speech server. Try a shorter sample or open the Space below and retry.')}
  finally{clearTimeout(timeout)}
}
const styles='natural calm happy serious excited sad angry afraid disgusted'.split(' ');
const sample=s=>'samples/'+voiceData.version+'/'+(s==='natural'?'hello':s)+'.wav';
const scriptMenu=$('script'),promptField=$('prompt');
for(const style of styles)$('style').add(new Option(style[0].toUpperCase()+style.slice(1),style));
for(const [i,line] of voiceData.prompts.entries()){
  const excerpt=line.length>50?line.slice(0,49)+'…':line;
  scriptMenu.add(new Option(String(i+1).padStart(2,'0')+' · '+excerpt,String(i)));
}
const player=$('player');
function clearVoice(){
  player.pause();
  if(player.src.startsWith('blob:'))URL.revokeObjectURL(player.src);
  player.removeAttribute('src');
  player.load();
  $('save').disabled=true;
  $('save').onclick=null;
  $('tryASR').hidden=true;
  $('tryASR').onclick=null;
  $('length').textContent=promptField.value.length+' / 240';
  $('voiceStatus').textContent='Press Generate WAV to hear your text in the selected style.';
}
let draft='';
scriptMenu.onchange=()=>{
  const choice=scriptMenu.value;
  promptField.value=choice==='custom'?draft:choice==='train'?voiceData.announcement:voiceData.prompts[Number(choice)];
  clearVoice();
  if(choice==='custom')promptField.focus();
};
promptField.oninput=()=>{
  scriptMenu.value='custom';
  draft=promptField.value;
  clearVoice();
};
$('style').onchange=clearVoice;
promptField.value=voiceData.announcement;
$('length').textContent=promptField.value.length+' / 240';
function play(src,label){
  $('compare').pause();
  player.src=src;
  $('save').disabled=false;
  $('save').onclick=()=>{
    const a=document.createElement('a');
    a.href=src;a.download='NamakTTS-'+voiceData.version+'-'+label+'.wav';a.click();
  };
  player.play().catch(()=>{});
}
$('demo').onclick=()=>{
  const s=$('style').value;
  clearVoice();
  play(sample(s),'example-'+s);
  $('voiceStatus').textContent='Prepared train announcement · '+s+' · 0.8 voice';
};
$('speak').onclick=async()=>{
  const s=$('style').value,text=promptField.value.trim();
  clearVoice();
  if(!text)return $('voiceStatus').textContent='Enter a sentence first.';
  const controls=['speak','demo','prompt','script','style'];
  for(const id of controls)$(id).disabled=true;
  const start=performance.now();
  $('voiceStatus').textContent='Generating speech…';
  try{
    const [encoded,ms,engine]=await call('voice08',[text,s]);
    if(engine!=='NamakTTS '+voiceData.version)throw Error('The speech service version changed. Reload Namak Lab to try again.');
    const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
    const wav=new DataView(bytes.buffer);
    if(bytes.length<=44||wav.getUint32(0)!==0x52494646||wav.getUint32(8)!==0x57415645||
      wav.getUint16(20,true)!==1||wav.getUint16(22,true)!==1||wav.getUint32(24,true)!==24000||
      wav.getUint16(34,true)!==16||wav.getUint32(36)!==0x64617461||wav.getUint32(40,true)!==bytes.length-44)
      throw Error('The server returned an incomplete WAV. Please try again.');
    const blob=new Blob([bytes],{type:'audio/wav'});
    play(URL.createObjectURL(blob),s);
    $('tryASR').hidden=true;
    if((bytes.length-44)/48000<=30){
      $('tryASR').hidden=false;
      $('tryASR').onclick=()=>{
        if($('train').disabled)return;
        choose(blob,'NamakTTS '+voiceData.version+' · '+s);
        location.hash='listen';
      };
    }
    $('voiceStatus').textContent=engine+' · '+s+' · '+Math.round(ms)+' ms on server · '+((performance.now()-start)/1000).toFixed(2)+' s total · '+((bytes.length-44)/48000).toFixed(2)+' s audio';
  }catch(e){$('voiceStatus').textContent=e.message}
  finally{for(const id of controls)$(id).disabled=false}
};
let pair;
function shuffle(){
  const a=Math.floor(Math.random()*styles.length);
  pair=[styles[a],styles[(a+1+Math.floor(Math.random()*(styles.length-1)))%styles.length]];
  $('compare').pause();$('compare').removeAttribute('src');$('compare').load();
  $('reveal').textContent='';
}
for(let i=0;i<2;i++)$('clip'+i).onclick=()=>{
  $('player').pause();$('compare').src=sample(pair[i]);$('compare').play().catch(()=>{});
};
$('show').onclick=()=>$('reveal').textContent='A · '+pair[0]+'   /   B · '+pair[1];
$('again').onclick=shuffle;shuffle();
let recorder,micTimer,clip;
function stopMic(){if(recorder?.state==='recording')recorder.stop();recorder?.stream.getTracks().forEach(t=>t.stop());clearTimeout(micTimer)}
window.addEventListener('pagehide',stopMic);
function choose(blob,name){
  const a=$('recording');
  if(a.src.startsWith('blob:'))URL.revokeObjectURL(a.src);
  clip=blob;a.src=URL.createObjectURL(blob);
  $('filename').textContent=name;
  $('transcribe').disabled=false;$('copy').disabled=true;
  $('transcript').textContent='Ready to transcribe.';$('asrStatus').textContent='';
}
$('file').onchange=e=>{
  const file=e.target.files[0];
  if(file)choose(file,file.name);
  e.target.value='';
};
$('train').onclick=async()=>{
  lockAudio(true);
  try{
    const f=await fetch('samples/train.wav');if(!f.ok)throw Error();
    choose(await f.blob(),'Train announcement · 4.6 s');
  }catch{$('asrStatus').textContent='Sample unavailable. Choose a local file.'}
  finally{lockAudio(false);$('transcribe').disabled=!clip}
};
function lockAudio(b){for(const id of ['file','train','transcribe','record','liveToggle','liveExample'])$(id).disabled=b}
$('record').onclick=async()=>{
  if(recorder?.state==='recording')return stopMic();
  let stream;
  try{
    lockAudio(true);$('recording').pause();
    stream=await navigator.mediaDevices.getUserMedia({audio:true});
    if($('listenpanel').hidden){stream.getTracks().forEach(t=>t.stop());lockAudio(false);$('transcribe').disabled=!clip;return}
    const chunks=[];recorder=new MediaRecorder(stream);
    recorder.ondataavailable=e=>chunks.push(e.data);
    recorder.onstop=()=>{
      stream.getTracks().forEach(t=>t.stop());clearTimeout(micTimer);
      $('record').textContent='● Record';lockAudio(false);
      choose(new Blob(chunks,{type:recorder.mimeType}),'Microphone recording');
    };
    recorder.start();$('record').disabled=false;$('record').textContent='■ Stop';
    $('filename').textContent='Recording locally…';micTimer=setTimeout(stopMic,29500);
  }catch{
    stream?.getTracks().forEach(t=>t.stop());lockAudio(false);$('transcribe').disabled=!clip;
    $('asrStatus').textContent='Microphone unavailable. Check permission or choose a file.';
  }
};
async function convert(file){
  if(file.size>12*1024*1024)throw Error('Choose a file under 12 MiB.');
  const ctx=new AudioContext();
  let track;
  try{track=await ctx.decodeAudioData(await file.arrayBuffer())}
  catch{throw Error('This browser could not read the file. Try WAV or MP3.')}
  finally{await ctx.close()}
  if(track.duration<.1||track.duration>30)throw Error('Choose a clip between 0.1 and 30 seconds.');
  const offline=new OfflineAudioContext(1,Math.round(track.duration*16000),16000);
  const src=offline.createBufferSource();src.buffer=track;src.connect(offline.destination);src.start();
  const pcm=(await offline.startRendering()).getChannelData(0);
  const bytes=new Uint8Array(pcm.length*2),view=new DataView(bytes.buffer);
  pcm.forEach((x,i)=>view.setInt16(i*2,Math.min(32767,Math.max(-32768,Math.round(x*32768))),true));
  let raw='';
  for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));
  return btoa(raw);
}
$('transcribe').onclick=async()=>{
  lockAudio(true);$('copy').disabled=true;
  $('asrStatus').textContent='Preparing audio…';$('transcript').textContent='';
  try{
    const payload=await convert(clip),start=performance.now();
    $('asrStatus').textContent='Transcribing…';
    const [text,ms,engine]=await call('listen23',[payload]);
    if(!['NamakASR 2.3.0 Fast','NamakSSR 2.3.0 Fast'].includes(engine))
      throw Error('The recognition service version changed. Reload Namak Lab to try again.');
    $('transcript').textContent=text||'No words detected.';
    $('copy').disabled=!text;
    $('asrStatus').textContent='NamakASR 2.3.0 Fast · '+Math.round(ms)+' ms on server · '+((performance.now()-start)/1000).toFixed(2)+' s including network';
  }catch(e){$('asrStatus').textContent=e.message}
  finally{lockAudio(false)}
};
$('copy').onclick=async()=>{
  try{await navigator.clipboard.writeText($('transcript').textContent);$('asrStatus').textContent='Copied.'}
  catch{$('asrStatus').textContent='Select and copy the transcript manually.'}
};
window.addEventListener('hashchange',render);
render();
