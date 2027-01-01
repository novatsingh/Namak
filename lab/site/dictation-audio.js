// Convert the device rate (including 44.1 kHz) to 20 ms mono PCM16
// packets. A weighted sample average preserves phase across render calls.
class DictationFrames {
  constructor(rate,send){
    this.rate=rate;this.send=send;
    this.frame=new Int16Array(320);
    this.n=this.phase=this.total=0;
  }
  flush(){if(this.n)this.send(this.frame);this.n=0}
  process(x){
    for(const sample of x){
      let left=16000;
      while(left>0){
        const part=Math.min(left,this.rate-this.phase);
        this.total+=sample*part;this.phase+=part;left-=part;
        if(this.phase===this.rate){
          this.frame[this.n++]=Math.max(-32768,Math.min(32767,Math.round(this.total*32768/this.rate)));
          this.phase=this.total=0;
          if(this.n===320){
            this.send(this.frame);
            this.frame=new Int16Array(320);this.n=0;
          }
        }
      }
    }
  }
}
if(typeof AudioWorkletProcessor!=='undefined'){
  class DictationAudio extends AudioWorkletProcessor {
    constructor(){
      super();
      this.pcm=new DictationFrames(sampleRate,frame=>this.port.postMessage(frame,[frame.buffer]));
      this.port.onmessage=()=>{
        this.pcm.flush();
        this.port.postMessage(null);
        this.closed=true;
      };
    }
    process(inputs){
      if(this.closed)return false;
      if(inputs[0]?.[0])this.pcm.process(inputs[0][0]);
      return true; // Silent output prevents microphone feedback.
    }
  }
  registerProcessor('dictation-audio',DictationAudio);
}
