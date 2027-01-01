"""Run against a local Pages build, optionally exercising the external CPU service."""
import argparse, functools, http.server, shutil, threading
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

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('google-chrome'),
        args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    page = browser.new_page(viewport={'width':1280,'height':900})
    page.on('pageerror',lambda e: print(e))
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
    page.click('#demo')
    page.wait_for_function('document.querySelector("#player").duration>0')
    page.click('#show')
    expect(page.locator('#reveal')).to_contain_text('B ·')
    fits()
    if args.live:
        page.fill('#prompt','Welcome to the Namak voice demo.')
        page.click('#speak')
        expect(page.locator('#speak')).to_be_enabled(timeout=100000)
        print(page.inner_text('#voiceStatus'))
        expect(page.locator('#voiceStatus')).to_contain_text('ms on server')
    page.click('a[href="#listen"]')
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
        expect(page.locator('#transcript')).to_contain_text('train leaves')
    page.click('#train')
    expect(page.locator('#filename')).to_contain_text('Train announcement')
    if args.live:
        page.click('#transcribe')
        expect(page.locator('#transcribe')).to_be_enabled(timeout=100000)
        print(page.inner_text('#asrStatus'),page.inner_text('#transcript'))
        expect(page.locator('#transcript')).to_contain_text('train leaves')
    page.goto(args.url+'folio/')
    expect(page.get_by_text('Folio',exact=True).first).to_be_visible()
    browser.close()
