"""Public CPU demos. Only short English text and bounded signed 16-bit PCM."""
import base64, hashlib, io, os, subprocess as sp, sys, tempfile, time, wave
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import gradio as gr

TTS='NamakTTS/5c1804fa6da3822f8e27a298c8ab284421112d2d'
SSR='NamakASR/19db63932bfc4bb0550a88df2cdc7eea0f798cb1'
ROOT=Path(tempfile.mkdtemp(prefix="namak-"))
STYLES="natural calm happy serious excited sad angry afraid disgusted".split()
FILES={
'VERSION':'aaf6721dc37c40b4233accfc081f25776ff3bd1d2a4b9d5cea760d1c2cf86665',
'atlas/atlas_tts/data/size.txt':'078e269defcddb6ca412acb855d99d99868dd0e15e61eed31b7e6ebcc2df9190',
'namaktts.py':'426b218e9300b6dae9059369c38b8c343214c8afdc4737dcc864cb4e46926b46',
'pronunciation.py':'706c0bd17178c3a286d3d7518a5ec4cd4bd226b4ba55c44eca92ab17948ffd5a',
'dictionary.json':'3d6e703f6cae2ee5b66e1da24f56fee723794a45edef702300375eed977e1318',
'bin/namaktts-worker':'4f91aa89ffb32e4a6eb875367e82ce220d149adb176acac4c8250293f161210a',
'atlas/atlas_tts/data/front.bin':'c542d979e4bfc434d19783f423eecdac8f5bad75bf2e71b63e6e9aebdd8c8004',
'atlas/atlas_tts/data/weights.bin':'407e36c0568e2cb517cd6605ab99eeca32c0d65f558205f7a2c3fbf9b69cfc04',
'ssr/VERSION':'a42caf4a54bbbe27aa45b6efbc6356c5e299b19763e728b6cdb7201b02ebbe36',
'bin/namakssr-avx2':'2bcb5638028680db5a119e3028ef00e519dc3a305e8e51306fdc4d3ce70bba05'}
MODEL='NamakASR/1f1511f09d3f33d150595bef6eeb8a079fe3c2cd'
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
    data=fetch(source+'/'+name.removeprefix('ssr/'))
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

def voice_versioned(text,style):
    raw,ms=voice(text,style)
    return raw,ms,engine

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

def listen_versioned(payload):
    transcript,ms=listen(payload)
    return transcript,ms,recognizer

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
    engine=run([sys.executable,ROOT/'namaktts.py','--version'])
    if engine!='NamakTTS 0.8.1':raise RuntimeError('Unexpected voice engine')
    recognizer="NamakASR "+(ROOT/'ssr/VERSION').read_text().strip()+" Fast"
    if recognizer!='NamakASR 2.3.0 Fast':raise RuntimeError('Unexpected recognition engine')
    with gr.Blocks(title='Namak Lab',delete_cache=(900,900)) as app:
        gr.Markdown('# Namak Lab\nEnglish speech tools by [Novat](https://github.com/novatsingh). Use public examples only. Inputs are processed on this hosted Space. [Offline downloads](https://github.com/novatsingh/Namak).')
        with gr.Tab(engine):
            text=gr.Textbox(value='The train leaves at seven in the morning.',label='English text · up to 240 characters')
            style=gr.Dropdown(STYLES,value='natural',label='Style')
            button=gr.Button('Generate speech',variant='primary')
            sound=gr.Audio(label='24 kHz WAV')
            elapsed=gr.Number(label='Generation time in ms')
            button.click(play,[text,style],[sound,elapsed],api_name='play')
            with gr.Accordion('Inspect the voice spectrum',open=False):
                gr.Markdown('Compare energy by frequency over time. Brighter regions have more energy. This optional view uses a shared GPU.')
                gr.Button('Plot spectrogram').click(spectrum,sound,gr.Image(label='Spectrum · time from left to right'),api_name='spectrum')
            gr.Button(visible=False).click(voice,[text,style],[gr.Textbox(visible=False),elapsed],api_name='voice')
            gr.Button(visible=False).click(voice_versioned,[text,style],
                [gr.Textbox(visible=False),elapsed,gr.Textbox(visible=False)],api_name='voice08')
        with gr.Tab(recognizer):
            clip=gr.Audio(sources=['upload','microphone'],label='English speech · 30 seconds max')
            submit=gr.Button('Transcribe',variant='primary')
            transcript=gr.Textbox(label='Transcript')
            ms=gr.Number(label='Transcription time in ms')
            submit.click(hear,clip,[transcript,ms],api_name='hear')
            gr.Button(visible=False).click(listen,gr.Textbox(visible=False),[transcript,ms],api_name='listen')
            gr.Button(visible=False).click(listen_versioned,gr.Textbox(visible=False),
                [transcript,ms,gr.Textbox(visible=False)],api_name='listen23')
        gr.Markdown('NamakTTS adapts [Atlas](https://github.com/novatsingh/NamakTTS/blob/main/NOTICE). NamakASR uses the [SpeedASR checkpoint](https://github.com/novatsingh/NamakASR/blob/main/NOTICE).')
    app.queue(max_size=12,default_concurrency_limit=1).launch(max_file_size='10mb',show_error=False)
