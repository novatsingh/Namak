"""Check the actual Cocoa app and install the UIKit app in an available simulator."""
import json,subprocess as sp,time
from pathlib import Path

def capture(*args):return sp.check_output(args,text=True,timeout=60).strip()
def sim(*args):
    print('simctl',*args,flush=True)
    return sp.check_output(['xcrun','simctl',*args],text=True,timeout=240).strip()
app='dist/Folio.app/Contents/MacOS/NamakApp'
assert capture(app,'--self-test')=='1'
print('Native AppKit button and screen update passed',flush=True)
# Simulator service startup and runtime mounting can exceed one minute on cold runners.
try:runtimes=json.loads(sim('list','devices','available','-j'))['devices']
except sp.TimeoutExpired:
    print('Retrying simulator discovery after initial startup',flush=True)
    runtimes=json.loads(sim('list','devices','available','-j'))['devices']
phones=[dev for runtime,devices in runtimes.items() if '.iOS-' in runtime
        for dev in devices if dev['name'].startswith('iPhone')]
if not phones:raise RuntimeError('No iOS simulator runtime installed')
device=phones[-1]
uid=device['udid']
bundle='org.namak.folio'
print('Simulator',device['name'],flush=True)
if device['state']!='Booted':sim('boot',uid)
try:
    sp.run(['xcrun','simctl','bootstatus',uid,'-b'],check=True,timeout=300)
    sim('install',uid,'dist/iOS/Folio.app')
    print(sim('launch',uid,bundle,'--self-test'))
    data=Path(sim('get_app_container',uid,bundle,'data'))
    result=data/'Documents/test-result.txt'
    for attempt in range(60):
        if result.is_file():break
        time.sleep(1)
    assert result.read_text()=='1'
    print('UIKit simulator first action and state passed',flush=True)
    time.sleep(2)
    sim('io',uid,'screenshot','dist/Folio-iOS.png')
finally:
    if device['state']!='Booted':sim('shutdown',uid)
