"""Run against a local Pages build, optionally exercising the external CPU service."""
import argparse, functools, http.server, shutil, threading, wave, hashlib
from urllib.request import urlopen
from pathlib import Path
import os, tempfile
from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--live',action='store_true')
parser.add_argument('--url')
args = parser.parse_args()
if not args.url:
    server = http.server.ThreadingHTTPServer(('127.0.0.1',0),
        functools.partial(http.server.SimpleHTTPRequestHandler,directory='dist/lab'))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    args.url = f'http://127.0.0.1:{server.server_port}/'

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    mic=Path(tmp)/'mic.wav'
    with urlopen(args.url+'samples/train.wav',timeout=45) as r:
        mic.write_bytes(r.read())
    assert hashlib.sha256(mic.read_bytes()).hexdigest()=='c4703596fddacd4cfc0528f9f45eab5a6334dd55433039c347b6161995714d69'
    chrome = None if os.environ.get('GITHUB_ACTIONS') else shutil.which('google-chrome') or shutil.which('chromium')
    browser = pw.chromium.launch(executable_path=chrome,
        args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+str(mic)])
    page = browser.new_page(viewport={'width':1280,'height':900})
    print('Test browser',browser.version)
    page.on('pageerror',lambda e: print(e))
    posts=[]
    page.on('request',lambda r: posts.append(r.url) if r.method=='POST' else None)
    page.goto(args.url)
    def fits():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    fits()
    for i, expected in enumerate(['6765','3','नमक\n3\n9','[2,3,5,7]','9']):
        page.select_option('#example',index=i)
        page.click('#run')
        expect(page.locator('#output')).to_have_text(expected,timeout=45000)
        print('Wasm',i,expected)
    page.fill('#editor','fn main(){print(0-1);}')
    page.click('#run')
    expect(page.locator('#output')).to_contain_text('overflow',timeout=45000)
    page.fill('#editor','fn main(){print(wrapping_add(18446744073709551615,1));}')
    page.click('#run')
    expect(page.locator('#output')).to_have_text('0',timeout=45000)
    page.click('#reset')
    page.set_viewport_size({'width':360,'height':810})
    fits()
    page.click('a[href="#voice"]')
    expect(page.locator('#version')).to_have_text('NamakTTS / v0.8.1')
    expect(page.locator('#script option')).to_have_count(23)
    expect(page.locator('#downloads a')).to_have_count(3)
    for a in page.locator('#downloads a').all():
        assert a.get_attribute('href').startswith('https://github.com/novatsingh/NamakTTS/releases/download/v0.8.2/NamakTTS-0.8.2-')
    expect(page.locator('#style option')).to_have_count(9)
    page.fill('#prompt','A custom draft.')
    for i in range(21):
        page.select_option('#script',value=str(i))
        assert 0<len(page.input_value('#prompt'))<=240
    page.select_option('#script',value='custom')
    expect(page.locator('#prompt')).to_have_value('A custom draft.')
    page.select_option('#script',value='train')
    fits()
    for style in 'natural calm happy serious excited sad angry afraid disgusted'.split():
        page.select_option('#style',value=style)
        expect(page.locator('#save')).to_be_disabled()
        page.click('#demo')
        page.wait_for_function('document.querySelector("#player").duration>0')
        assert 'samples/0.8.1/' in page.get_attribute('#player','src')
        expect(page.locator('#save')).to_be_enabled()
    page.click('#show')
    expect(page.locator('#reveal')).to_contain_text('B ·')
    page.fill('#prompt',' ')
    page.click('#speak')
    expect(page.locator('#voiceStatus')).to_contain_text('Enter a sentence')
    expect(page.locator('#save')).to_be_disabled()
    assert page.get_attribute('#player','src') is None
    fits()
    if args.live:
        def generate(style):
            page.select_option('#style',value=style)
            page.click('#speak')
            expect(page.locator('#speak')).to_be_enabled(timeout=100000)
            print(page.inner_text('#voiceStatus'))
            expect(page.locator('#voiceStatus')).to_contain_text('NamakTTS 0.8.1 · '+style)
            expect(page.locator('#voiceStatus')).to_contain_text('ms on server')
            page.wait_for_function('document.querySelector("#player").duration>0')
            with page.expect_download() as download:
                page.click('#save')
            path=download.value.path()
            with wave.open(str(path)) as f:
                assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(24000,2,1)
                assert f.getnframes()>2400
                return hashlib.sha256(f.readframes(f.getnframes())).digest()
        page.select_option('#script',value='0')
        generate('natural')
        page.fill('#prompt','Welcome to the Namak voice demo.')
        expect(page.locator('#save')).to_be_disabled()
        assert generate('natural')!=generate('happy')
        fits()
        page.click('#tryASR')
        expect(page.locator('#filename')).to_contain_text('NamakTTS 0.8.1 · happy')
        expect(page.locator('#transcript')).to_have_text('Ready to transcribe.')
        page.click('#transcribe')
        expect(page.locator('#transcribe')).to_be_enabled(timeout=100000)
        expect(page.locator('#asrStatus')).to_contain_text('NamakASR 2.3.0 Fast')
        print('Round trip',page.inner_text('#transcript'))
    else:
        page.click('a[href="#listen"]')
    expect(page.locator('#version')).to_have_text('NamakASR / v2.4.1 Live')
    assert 'ssr' not in page.locator('body').inner_text().lower()
    expect(page.locator('#source')).to_have_attribute('href','https://github.com/novatsingh/NamakASR')
    expect(page.locator('#downloads a')).to_have_count(4)
    for a in page.locator('#downloads a').all():
        assert a.get_attribute('href').startswith('https://github.com/novatsingh/NamakASR/releases/download/v2.4.2/NamakASR-2.4.2-')
    fits()
    # Exercise paced PCM, browser microphone conversion, and final capture
    # with the same verified train recording. Live mode must never POST audio.
    before=posts.copy()
    page.click('#liveExample')
    page.wait_for_function('''document.querySelector("#liveDraft").textContent.length>0 ||
        document.querySelector("#liveToggle").textContent==="Start live"''',timeout=170000)
    print('Local engine status',page.inner_text('#liveState'))
    expect(page.locator('#liveDraft')).not_to_be_empty()
    print('Live sample',page.inner_text('#liveState'),page.inner_text('#liveDraft'))
    expect(page.locator('#liveSaved')).to_have_text('The train leaves at seven in the morning. Please meet me at the station.',timeout=30000)
    expect(page.locator('#liveCopy')).to_be_enabled(timeout=12000)
    expect(page.locator('#liveDraft')).to_be_empty()
    page.click('#liveToggle')
    try:
        expect(page.locator('#liveToggle')).to_have_text('Stop live',timeout=15000)
        expect(page.locator('#liveDraft')).not_to_be_empty(timeout=25000)
    except Exception:
        print('Capture failed',page.inner_text('#liveToggle'),page.inner_text('#liveState'))
        raise
    print('Simulated microphone',page.get_attribute('#liveText','data-capture'),page.inner_text('#liveState'),page.inner_text('#liveDraft'))
    # Check the beginning on the first pass, before the fake mic can loop.
    expect(page.locator('#liveSaved')).to_have_text('The train leaves at seven in the morning.',timeout=5000)
    page.click('#liveToggle')
    expect(page.locator('#liveToggle')).to_have_text('Start live',timeout=15000)
    expect(page.locator('#liveDraft')).to_be_empty()
    print('Mic stopped',page.inner_text('#liveSaved'))
    page.click('#liveToggle')
    expect(page.locator('#liveToggle')).to_have_text('Stop live',timeout=15000)
    page.click('a[href="#voice"]')
    expect(page.locator('#liveToggle')).to_have_text('Start live',timeout=15000)
    page.click('a[href="#listen"]')
    assert posts==before, 'Live dictation must stay local'
    fits()
    page.click('#record')
    expect(page.locator('#record')).to_contain_text('Stop')
    page.wait_for_timeout(650)
    page.click('#record')
    expect(page.locator('#filename')).to_contain_text('Microphone recording')
    page.set_input_files('#file','examples/sample.bin')
    page.click('#transcribe')
    expect(page.locator('#asrStatus')).to_contain_text('could not read')
    clip = page.request.get(args.url+'samples/train.wav')
    assert clip.ok
    page.set_input_files('#file', dict(name='test-upload.wav',mimeType='audio/wav',buffer=clip.body()))
    expect(page.locator('#filename')).to_have_text('test-upload.wav')
    if args.live:
        page.click('#transcribe')
        expect(page.locator('#transcribe')).to_be_enabled(timeout=100000)
        expect(page.locator('#asrStatus')).to_contain_text('NamakASR 2.3.0 Fast')
        expect(page.locator('#transcript')).to_contain_text('train leaves')
    page.click('#train')
    expect(page.locator('#filename')).to_contain_text('Train announcement')
    if args.live:
        page.click('#transcribe')
        expect(page.locator('#transcribe')).to_be_enabled(timeout=100000)
        print(page.inner_text('#asrStatus'),page.inner_text('#transcript'))
        expect(page.locator('#asrStatus')).to_contain_text('NamakASR 2.3.0 Fast')
        expect(page.locator('#transcript')).to_contain_text('train leaves')
    page.goto(args.url+'folio/')
    expect(page.get_by_text('Folio',exact=True).first).to_be_visible()
    browser.close()
