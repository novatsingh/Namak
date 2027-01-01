// Convert the device rate (including 44.1 kHz) to 20 ms mono PCM16
// packets. A weighted sample average preserves phase across render calls.
class DictationAudio extends AudioWorkletProcessor {
  constructor(){
    super();
    this.frame=new Int16Array(320);
    this.n=this.phase=this.total=0;
    this.port.onmessage=()=>{
      if(this.n)this.port.postMessage(this.frame);
      this.port.postMessage(null);
      this.closed=true;
    };
  }
  process(inputs){
    if(this.closed)return false;
    const x=inputs[0][0];
    if(!x)return true;
    for(const sample of x){
      let left=16000;
      while(left>0){
        const part=Math.min(left,sampleRate-this.phase);
        this.total+=sample*part;this.phase+=part;left-=part;
        if(this.phase===sampleRate){
          this.frame[this.n++]=Math.max(-32768,Math.min(32767,Math.round(this.total*32768/sampleRate)));
          this.phase=this.total=0;
          if(this.n===320){
            this.port.postMessage(this.frame,[this.frame.buffer]);
            this.frame=new Int16Array(320);this.n=0;
          }
        }
      }
    }
    // The worklet output stays silent to avoid microphone feedback.
    return true;
  }
}
registerProcessor('dictation-audio',DictationAudio);
