"""Repackage this extension using the original VSIX metadata template."""
import zipfile
from pathlib import Path
p=Path(__file__).parent
version=(p.parent/'VERSION').read_text().strip()
with zipfile.ZipFile(p/'Namak-0.19.0.vsix') as template,zipfile.ZipFile(p/f'Namak-{version}.vsix','x',zipfile.ZIP_DEFLATED) as z:
    for name in template.namelist():
        if name.startswith('extension/'):data=(p/name.split('/')[1]).read_bytes()
        else:data=template.read(name).replace(b'0.19.0',version.encode())
        z.writestr(name,data)
