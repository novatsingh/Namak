"""Exercise the generated HTML in a real browser, both offline and with SQLite."""
import os, tempfile
from playwright.sync_api import sync_playwright,expect
from test21 import server
from test22 import root,cli,build,Path

def exercise(page,url,mode):
    page.goto(url)
    expect(page.locator('#mode')).to_have_text(mode)
    expect(page.locator('#empty')).to_have_text('Your first note will appear here.')
    draft,save=page.locator('#draft'),page.locator('#save')
    expect(save).to_be_disabled()
    draft.fill('X'*501)
    expect(save).to_be_disabled()
    note='नमक 🚀 <b>test</b>'
    draft.fill(note)
    expect(page.locator('#length')).to_have_text(f'{len(note)} / 500')
    save.click()
    expect(page.locator('li')).to_have_text(note)
    expect(page.locator('li b')).to_have_count(0)
    expect(draft).to_have_value('')
    page.reload()
    expect(page.locator('li')).to_have_text(note)
    draft.fill('second')
    save.click()
    expect(page.locator('li')).to_have_text(['second',note])
    expect(page.locator('#error')).to_be_empty()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    print(mode, page.viewport_size,'passed save, literal markup, Unicode, length limits, ordering and reload')

with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
    d=Path(tmp)
    demo=root/'examples/web'
    build(demo/'notes.namak',d/'site',demo/'index.html')
    file=d/'site/index.html'
    browser=p.chromium.launch(executable_path=os.environ.get('CHROME_BIN'))
    print('Chromium',browser.version)
    page=browser.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    exercise(page,file.as_uri(),'Offline')
    page.set_viewport_size({'width':1280,'height':800})
    with server(d,*cli,'run',root/'examples/notes.namak','0',file) as url:
        exercise(page,url,'Local SQLite')
    build(root/'examples/ui/folio.namak',d/'folio')
    page.goto((d/'folio/index.html').as_uri())
    def tap(label):page.get_by_role('button',name=label,exact=True).click(timeout=5000)
    tap('Add 5 pages')
    tap('Session settings')
    tap('15 pages')
    expect(page.locator('p')).to_have_text('10 pages to your goal of 15')
    page.reload()
    expect(page.locator('strong')).to_have_text('5')
    tap('Session settings')
    tap('Start a new session')
    tap('Keep reading')
    expect(page.locator('strong')).to_have_text('5')
    tap('Session settings')
    tap('Start a new session')
    tap('Clear page count')
    expect(page.locator('p')).to_have_text('15 pages to your goal of 15')
    print('Folio passed actions, goal, persistence, cancel and reset')
    assert not errors,errors
    browser.close()
