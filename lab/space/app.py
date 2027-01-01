"""Public CPU demos. Only short English text and bounded signed 16-bit PCM."""
import base64, hashlib, io, os, subprocess as sp, sys, tempfile, time, wave
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import gradio as gr

TTS='NamakTTS/f63f6b1a7171d263cfd17a4e20553185becb6867'
SSR='NamakSSR/e91fbb4c00b19e51b83c4a5899a3720ee12b89f4'
ROOT=Path(tempfile.mkdtemp(prefix="namak-"))
STYLES="natural calm happy serious excited sad angry afraid disgusted".split()
FILES={
'atlas/atlas_tts/data/size.txt':'078e269defcddb6ca412acb855d99d99868dd0e15e61eed31b7e6ebcc2df9190',
'namaktts.py':'e4abd366362864ea1d97b711be08533c870f41027c37e8a73898dcbeca97cb2b',
'pronunciation.py':'706c0bd17178c3a286d3d7518a5ec4cd4bd226b4ba55c44eca92ab17948ffd5a',
'dictionary.json':'3d6e703f6cae2ee5b66e1da24f56fee723794a45edef702300375eed977e1318',
'bin/namaktts-worker':'460128ec3158726ac25b82662988c0a2edd64f4e976d586593d05b64d1fd9057',
'atlas/atlas_tts/data/front.bin':'c542d979e4bfc434d19783f423eecdac8f5bad75bf2e71b63e6e9aebdd8c8004',
'atlas/atlas_tts/data/weights.bin':'407e36c0568e2cb517cd6605ab99eeca32c0d65f558205f7a2c3fbf9b69cfc04',
'bin/namakssr-avx2':'c5ac3e31baa2c29fbd7623c6b6459f3a35ee5a2ac95818892b232b65b04eeb5f'}
MODEL='NamakSSR/1f1511f09d3f33d150595bef6eeb8a079fe3c2cd'
def fetch(loc):
    for attempt in range(4):
        try:
            with urlopen('https://raw.githubusercontent.com/novatsingh/'+loc,timeout=35) as response:
                return response.read(6000000)
        except OSError:
            if attempt==3:raise
            time.sleep(2**attempt)
def install(name):
    source=SSR if 'ssr' in name else TTS
    data=fetch(source+'/'+name)
    if hashlib.sha256(data).hexdigest()!=FILES[name]:raise ValueError(name+' checksum mismatch')
    dest=ROOT/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    if name.startswith('bin/'):dest.chmod(0o700)

def setup():
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(install,FILES))
        with (ROOT/'model').open('wb') as out:
            for part in pool.map(fetch,[MODEL+f'/part-{i:02}' for i in range(14)]):out.write(part)
    if hashlib.sha256((ROOT/'model').read_bytes()).hexdigest()!='b68a86414a20c9c24d809efbc07c9afedf2da2daed280f99a903f99b90097728':
        raise ValueError('Model checksum mismatch')
    print('Verified Namak speech assets',flush=True)

def run(args):
    result=sp.run(args,cwd=ROOT,capture_output=True,timeout=20,env=dict(os.environ,NAMAK_THREADS='2'))
    if result.returncode:
        print('Engine status',result.returncode,flush=True)
        raise gr.Error('Could not process that sample. Try a shorter English phrase.')
    return result.stdout.decode().strip()

def voice(text,style):
    if style not in STYLES or not text.strip() or len(text)>240 or '\x00' in text:
        raise gr.Error('Enter 1–240 characters and choose a voice style.')
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'text.txt'
        dest=Path(tmp)/'result.wav'
        src.write_text(text,encoding='utf8')
        start=time.perf_counter()
        run([sys.executable,ROOT/'namaktts.py',src,dest,'--whole','--avx2','--style',style])
        return base64.b64encode(dest.read_bytes()).decode(),round(1000*(time.perf_counter()-start),2)

def listen(payload):
    if len(payload)>1280000:raise gr.Error('Limit each clip to 30 seconds.')
    pcm=base64.b64decode(payload,validate=True)
    if len(pcm)%2 or not 3200<=len(pcm)<=960000:raise gr.Error('Expected mono 16 kHz PCM, 0.1–30 seconds.')
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'clip.wav'
        with wave.open(str(src),'wb') as stream:
            stream.setparams((1,2,16000,0,'NONE','NONE'))
            stream.writeframes(pcm)
        start=time.perf_counter()
        transcript=run([ROOT/'bin/namakssr-avx2',ROOT/'model',src])
        return transcript,round(1000*(time.perf_counter()-start),2)

def play(text,style):
    import numpy as np
    raw,ms=voice(text,style)
    with wave.open(io.BytesIO(base64.b64decode(raw))) as w:
        return (24000,np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')),ms

def hear(clip):
    import numpy as np
    if clip is None:raise gr.Error('Choose audio first.')
    sr,arr=clip
    if len(arr)>sr*30:raise gr.Error('Limit each clip to 30 seconds.')
    if arr.ndim>1:arr=arr.mean(axis=1)
    samples=np.interp(np.arange(0,len(arr),sr/16000),np.arange(len(arr)),arr).astype('<i2')
    return listen(base64.b64encode(samples).decode())

if __name__=='__main__':
    import spaces
    import torch

    @spaces.GPU(duration=15)
    def spectrum(clip):
        # Optional visual comparison of intensity across frequencies and time.
        if clip is None:raise gr.Error('Generate speech first.')
        sr,data=clip
        if len(data)>sr*40:raise gr.Error('Choose a shorter phrase.')
        samples=torch.as_tensor(data.copy(),dtype=torch.float32,device='cuda')
        if samples.ndim>1:samples=samples.mean(dim=1)
        bins=torch.stft(samples,2048,hop_length=96,window=torch.hann_window(2048,device='cuda'),
                        pad_mode='constant',return_complex=True).abs()
        intensity=(20*torch.log10((bins/bins.max().clamp_min(1)).clamp_min(1e-4))+80)/80
        frame=torch.nn.functional.interpolate(intensity[:700].flip(0)[None,None],size=(320,1200),mode='area')[0,0]
        rgb=torch.stack((0.06+frame**2*.88,.1+frame*.88,.2+.65*torch.sqrt(frame)),dim=-1)
        return (rgb*255).byte().cpu().numpy()

    setup()
    with gr.Blocks(title='Namak Lab',delete_cache=(900,900)) as app:
        gr.Markdown('# Namak Lab\nEnglish speech tools by [Novat](https://github.com/novatsingh). Use public examples only. Inputs are processed on this hosted Space. [Offline downloads](https://github.com/novatsingh/Namak).')
        with gr.Tab('NamakTTS'):
            text=gr.Textbox(value='The train leaves at seven in the morning.',label='English text')
            style=gr.Dropdown(STYLES,value='natural',label='Style')
            button=gr.Button('Generate speech',variant='primary')
            sound=gr.Audio(label='24 kHz WAV')
            elapsed=gr.Number(label='Generation time in ms')
            button.click(play,[text,style],[sound,elapsed],api_name='play')
            with gr.Accordion('Inspect the voice spectrum',open=False):
                gr.Markdown('Compare energy by frequency over time. Brighter regions have more energy. This optional view uses a shared GPU.')
                gr.Button('Plot spectrogram').click(spectrum,sound,gr.Image(label='Spectrum · time from left to right'),api_name='spectrum')
            gr.Button(visible=False).click(voice,[text,style],[gr.Textbox(visible=False),elapsed],api_name='voice')
        with gr.Tab('NamakSSR'):
            clip=gr.Audio(sources=['upload','microphone'],label='English speech · 30 seconds max')
            submit=gr.Button('Transcribe',variant='primary')
            transcript=gr.Textbox(label='Transcript')
            ms=gr.Number(label='Transcription time in ms')
            submit.click(hear,clip,[transcript,ms],api_name='hear')
            gr.Button(visible=False).click(listen,gr.Textbox(visible=False),[transcript,ms],api_name='listen')
        gr.Markdown('NamakTTS adapts [Atlas](https://github.com/novatsingh/NamakTTS/blob/main/NOTICE). NamakSSR uses the [SpeedASR checkpoint](https://github.com/novatsingh/NamakSSR/blob/main/NOTICE).')
    app.queue(max_size=12,default_concurrency_limit=1).launch(max_file_size='10mb',show_error=False)
