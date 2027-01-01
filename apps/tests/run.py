"""Build fresh executables and run the app oracles without touching user builds."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as folder:
    for app in ('zip', 'search'):
        name = 'namak' + app
        exe = Path(folder) / name
        subprocess.run([sys.executable, 'namak.py', 'build', '--release', '--cpu',
                        'portable', '--cc', 'gcc', '--link', 'dynamic',
                        f'apps/{name}.namak', '-o', exe], cwd=root, check=True)
        subprocess.run([sys.executable, f'apps/tests/{app}.py', exe], cwd=root, check=True)
