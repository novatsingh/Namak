// Live dictation has its own transcript and never submits audio to the clip API.
(()=>{
  const el=id=>document.getElementById(id);
  const toggle=el('liveToggle'),sample=el('liveExample'),copy=el('liveCopy');
  const status=el('liveState'),draft=el('liveDraft'),saved=el('liveSaved'),view=el('liveText');
  let active=null,worker=null;
  function closeDevice(s){
    clearInterval(s.timer);
    s.stream?.getTracks().forEach(track=>track.stop());
    if(s.source){s.source.disconnect();s.source=null}
    if(s.node){
      if(s.node.port)s.node.port.onmessage=null;
      else s.node.onaudioprocess=null;
      s.node.disconnect();s.node=null;
    }
    if(s.ctx.state!=='closed')s.ctx.close().catch(()=>{});
  }
  function timing(s){
    if(!s.first)return '';
    const fromActivity=s.delay==null?'':' · '+s.delay+' ms from detected activity';
    return ' · First draft '+s.first+' ms from start'+fromActivity;
  }
  function finish(s,error){
    if(active!==s)return;
    active=null;
    clearTimeout(s.timeout);clearTimeout(s.flushTimer);clearTimeout(s.firstFrameTimer);
    closeDevice(s);
    if(error){worker?.terminate();worker=null}
    draft.textContent='';
    status.textContent=error||(saved.textContent?'Complete'+timing(s):'No speech detected.');
    toggle.disabled=false;toggle.textContent='Start live';
    sample.disabled=false;copy.disabled=!saved.textContent;
    el('listenpanel').classList.remove('capturing');
    lockAudio(false);el('transcribe').disabled=!clip;
    view.setAttribute('aria-busy','false');
  }
  function pump(s){
    if(active!==s||s.busy)return;
    if(s.queue.length){
      const frames=s.queue.splice(0);
      s.busy=true;
      worker.postMessage({frames},frames.map(x=>x.buffer));
    }else if(s.end){
      s.busy=true;
      worker.postMessage({flush:true});
    }
  }
  function accept(s,frame){
    if(active!==s||s.end)return;
    if(!s.elapsed)clearTimeout(s.firstFrameTimer);
    if(s.queue.length>=400)return finish(s,'This device fell behind. Dictation stopped to avoid losing audio silently.');
    if(s.onset==null){
      let sum=0;
      for(const v of frame)sum+=Math.abs(v);
      if(sum>=frame.length*120)s.onset=s.elapsed;
    }
    s.elapsed+=20;
    s.queue.push(frame);
    pump(s);
  }
  function drain(s){
    if(active!==s||s.end)return;
    s.end=true;closeDevice(s);pump(s);
  }
  function stop(){
    const s=active;
    if(!s||s.stopping)return;
    s.stopping=true;clearTimeout(s.firstFrameTimer);
    if(!s.started)return finish(s,'Live setup cancelled.');
    toggle.disabled=true;status.textContent='Finishing the last phrase…';
    s.stream?.getTracks().forEach(t=>t.stop());
    if(s.node?.port){
      s.node.port.postMessage('stop');
      s.flushTimer=setTimeout(()=>drain(s),150);
    }else{if(s.pcm)s.pcm.flush();drain(s)}
    s.timeout=setTimeout(()=>finish(s,'The recognizer timed out.'),30000);
  }
  async function capture(s){
    const ctx=s.ctx;
    if(s.demo){
      const file=await fetch('samples/train.wav');
      if(!file.ok)throw Error('Sample unavailable.');
      const bytes=await file.arrayBuffer();
      const audio=await ctx.decodeAudioData(bytes.slice(0));
      if(active!==s)return;
      const pcm=new Int16Array(bytes,44);
      s.source=ctx.createBufferSource();
      s.source.buffer=audio;s.source.connect(ctx.destination);
      let offset=0;
      s.started=performance.now();s.source.start();
      s.timer=setInterval(()=>{
        const limit=Math.floor((performance.now()-s.started)/20)*320;
        while(offset<pcm.length&&offset+320<=limit){
          const block=new Int16Array(320);
          block.set(pcm.subarray(offset,offset+320));offset+=320;
          accept(s,block);
        }
        if(offset>=pcm.length)stop();
      },5);
    }else{
      if(!navigator.mediaDevices?.getUserMedia)throw Error('Microphone capture requires a current browser and HTTPS.');
      // Select the capture path before opening the mic. Otherwise the
      // beginning of a phrase can be lost while a stalled module times out.
      status.textContent='Preparing microphone…';
      const useWorklet=await s.worklet;
      if(active!==s)return;
      status.textContent='Allow microphone access to begin.';
      const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,noiseSuppression:true,echoCancellation:true}});
      if(active!==s){stream.getTracks().forEach(t=>t.stop());return}
      s.stream=stream;
      status.textContent='Connecting microphone…';
      s.firstFrameTimer=setTimeout(()=>finish(s,'No microphone audio received. Check your input device and try again.'),10000);
      s.source=ctx.createMediaStreamSource(stream);
      if(useWorklet){
        s.node=new AudioWorkletNode(ctx,'dictation-audio');
        s.node.onprocessorerror=()=>finish(s,'Audio capture stopped. Try again.');
        s.node.port.onmessage=({data})=>data?accept(s,data):drain(s);
      }else{
        if(!ctx.createScriptProcessor)throw Error('This browser cannot capture live audio. Try a current browser.');
        s.pcm=new DictationFrames(ctx.sampleRate,f=>accept(s,f));
        s.node=ctx.createScriptProcessor(512,1,1);
        s.node.onaudioprocess=e=>s.pcm.process(e.inputBuffer.getChannelData(0));
      }
      view.dataset.capture=useWorklet?'worklet':'compatibility';
      stream.getAudioTracks()[0].onended=stop;
      s.started=performance.now();
      s.source.connect(s.node);s.node.connect(ctx.destination);
    }
    status.textContent=s.demo?'Playing sample · On device':'Listening · On device';
    toggle.textContent='Stop live';
  }
  function message(s,d){
    if(s!==active)return;
    if(d.error)return finish(s,d.error);
    if(d.progress!==undefined){status.textContent='Loading English model · '+d.progress+'%';return}
    if(d.ready){
      clearTimeout(s.timeout);
      capture(s).catch(e=>finish(s,e.name==='NotAllowedError'?'Allow microphone access or use Live sample.':e.message));
    }else if(d.ack){
      s.busy=false;pump(s);
    }else if(d.done){
      finish(s);
    }else if(d.text!==undefined){
      if(d.final){
        if(d.text)saved.textContent+=(saved.textContent?' ':'')+d.text;
        draft.textContent='';
      }else{
        draft.textContent=(saved.textContent&&d.text?' ':'')+d.text;
        if(!s.first&&d.text){
          s.first=Math.round(performance.now()-s.started);
          if(s.onset!=null&&s.onset<d.end)s.delay=Math.max(0,s.first-s.onset);
          status.textContent='Live'+timing(s);
        }
      }
      view.scrollTop=view.scrollHeight;
    }
  }
  function begin(demo){
    if(active)return;
    if(!window.WebAssembly||!window.AudioContext){status.textContent='Live mode needs a browser with WebAssembly and Web Audio.';return}
    let ctx;
    // Dictation needs a clock even on devices with no active output.
    const options={latencyHint:'interactive'};
    if(!demo&&'sinkId' in AudioContext.prototype)options.sinkId={type:'none'};
    try{ctx=new AudioContext(options)}
    catch{status.textContent='Audio is unavailable. Close other audio tabs and try again.';return}
    const s={demo,queue:[],elapsed:0,ctx};
    active=s;
    el('recording').pause();
    lockAudio(true);toggle.disabled=false;
    el('listenpanel').classList.add('capturing');
    toggle.textContent='Cancel';copy.disabled=true;
    saved.textContent=draft.textContent='';
    view.setAttribute('aria-busy','true');
    status.textContent=worker?'Starting…':'Loading English model · 70 MB';
    s.timeout=setTimeout(()=>finish(s,'Loading timed out. Check your connection and retry.'),180000);
    // Resume inside the click gesture. Some platforms wait for an input
    // or output before resolving resume(), so start the worker in parallel.
    s.ctx.resume().catch(e=>finish(s,e.message));
    if(!demo&&ctx.audioWorklet&&typeof AudioWorkletNode==='function'){
      let timer;
      s.worklet=Promise.race([
        ctx.audioWorklet.addModule('dictation-audio.js?v=2.4.1').then(()=>true,()=>false),
        new Promise(resolve=>{timer=setTimeout(()=>resolve(false),900)})
      ]).finally(()=>clearTimeout(timer));
    }
    try{
      if(!worker)worker=new Worker('dictation-worker.js?v=2.4.1');
      worker.onerror=()=>finish(s,'Could not start local recognition. Check your browser and retry.');
      worker.onmessage=({data})=>message(s,data);
      worker.postMessage({begin:true});
    }catch(e){finish(s,e.message)}
  }
  toggle.onclick=()=>active?stop():begin(false);
  sample.onclick=()=>begin(true);
  copy.onclick=async()=>{
    try{await navigator.clipboard.writeText(saved.textContent);status.textContent='Transcript copied.'}
    catch{status.textContent='Select the transcript and copy it manually.'}
  };
  window.addEventListener('pagehide',stop);
  window.addEventListener('hashchange',()=>{if(el('listenpanel').hidden)stop()});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
})();
