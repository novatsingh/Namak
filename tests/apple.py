"""Check the actual Cocoa app and install the UIKit app in an available simulator."""
import json,subprocess as sp,time,sys
from pathlib import Path

def capture(*args):return sp.check_output(args,text=True,timeout=60).strip()
def sim(*args):
    print('simctl',*args,flush=True)
    return sp.check_output(['xcrun','simctl',*args],text=True,timeout=240).strip()
if '--macos' in sys.argv:
    app='dist/Folio.app/Contents/MacOS/NamakApp'
    assert capture(app,'--self-test')=='1'
    print('Native AppKit button and screen update passed',flush=True)
    sys.exit(0)
# Simulator service startup and runtime mounting can exceed one minute on cold runners.
try:runtimes=json.loads(sim('list','devices','available','-j'))['devices']
except sp.TimeoutExpired:
    print('Retrying simulator discovery after initial startup',flush=True)
    runtimes=json.loads(sim('list','devices','available','-j'))['devices']
phones=[dev for runtime,devices in runtimes.items() if '.iOS-' in runtime
        for dev in devices if dev['name'].startswith('iPhone')]
if not phones:raise RuntimeError('No iOS simulator runtime installed')
device=next((d for d in phones if d['name'] in ('iPhone 16','iPhone 17')),phones[0])
uid=device['udid']
bundle='org.namak.folio'
print('Simulator',device['name'],flush=True)
if device['state']!='Booted':sim('boot',uid)
try:
    sp.run(['xcrun','simctl','bootstatus',uid,'-b'],check=True,timeout=300)
    sim('install',uid,'dist/iOS/Folio.app')
    data=Path(sim('get_app_container',uid,bundle,'data'))
    result=data/'Documents/test-result.txt'
    result.unlink(missing_ok=True)
    print('Launching UIKit test and monitoring the result in the simulator data directory',flush=True)
    process=sp.Popen(['xcrun','simctl','launch',uid,bundle,'--self-test'])
    for attempt in range(150):
        if process.poll() not in (None,0):raise RuntimeError('simctl launch failed')
        if attempt in (50,100):print('Waiting for UIKit action result',flush=True)
        if result.is_file():break
        time.sleep(1)
    if process.poll() is None:process.terminate()
    if not result.exists():
        print('iOS launch did not produce a callback result')
        for f in (Path.home()/'Library/Logs/DiagnosticReports').glob('NamakApp*.ips'):
            print(f.read_text()[:1500])
    assert result.read_text()=='1'
    print('UIKit simulator first action and state passed',flush=True)
    time.sleep(2)
    sim('io',uid,'screenshot','dist/Folio-iOS.png')
finally:
    if device['state']!='Booted':sim('shutdown',uid)
