"""Install the exact release APK and exercise visible controls through ADB."""
import re,subprocess as sp,time,xml.etree.ElementTree as ET
from pathlib import Path

def adb(*args):
    return sp.check_output(['adb',*map(str,args)],timeout=35)

version=Path('VERSION').read_text().strip()
pkg='org.namak.folio.v'+version.split('.')[1]
def launch():
    print(adb('shell','am','start','-W','-n',pkg+'/org.namak.runtime.MainActivity'))

def find(label,tap=False):
    deadline=time.monotonic()+45
    labels=[]
    waited=False
    while time.monotonic()<deadline:
        try:
            adb('shell','uiautomator','dump','/sdcard/window.xml')
            xml=ET.fromstring(adb('exec-out','cat','/sdcard/window.xml'))
            labels=[n.get('text') for n in xml.iter('node')]
            # A cold hosted Pixel can show a system launcher dialog over
            # Folio. Wait once for that specific launcher, never for app errors.
            if not waited and "Pixel Launcher isn't responding" in labels:
                for button in xml.iter('node'):
                    if button.get('text')=='Wait' and button.get('package')=='android':
                        x,y,r,b=map(int,re.findall('[0-9]+',button.get('bounds')))
                        adb('shell','input','tap',(x+r)//2,(y+b)//2)
                        waited=True
                        print('Waiting for the emulator launcher',flush=True)
                        break
                time.sleep(1)
                continue
            for n in xml.iter('node'):
                if label==n.get('text') and n.get('enabled')=='true':
                    if tap:
                        x,y,r,b=map(int,re.findall('[0-9]+',n.get('bounds')))
                        adb('shell','input','tap',(x+r)//2,(y+b)//2)
                    print('Verified',label,flush=True)
                    return
        except (ET.ParseError,sp.CalledProcessError):pass
        time.sleep(1)
    raise AssertionError((label,labels))

print(adb('devices'))
print(adb('install','-r','dist/Folio.apk'))
adb('logcat','-c')
try:
    launch()
    find('30 pages to your goal of 30')
    find('Add a page',True)
    find('29 pages to your goal of 30')
    find('Add 5 pages',True)
    find('24 pages to your goal of 30')
    find('Undo one page',True)
    find('25 pages to your goal of 30')
    adb('shell','am','force-stop',pkg)
    launch()
    find('25 pages to your goal of 30')
    find('Session settings',True)
    find('15 pages',True)
    find('10 pages to your goal of 15')
    find('Session settings',True)
    find('Start a new session',True)
    find('Keep reading',True)
    find('10 pages to your goal of 15')
    Path('dist/Folio-Android.png').write_bytes(adb('exec-out','screencap','-p'))
    find('Session settings',True)
    find('Start a new session',True)
    find('Clear page count',True)
    find('15 pages to your goal of 15')
finally:
    crash=adb('logcat','-b','crash','-d').decode(errors='replace')
    print(crash[-2200:])
    assert pkg not in crash
