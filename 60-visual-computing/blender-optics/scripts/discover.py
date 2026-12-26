"""Optional stdlib launcher probe. No installation or configuration writes."""
import argparse
import glob
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def candidates(explicit, profile, extra):
    exe = 'blender.exe' if os.name == 'nt' else 'blender'
    if explicit:
        yield explicit
    if profile:
        configured = json.loads(Path(profile).read_text(encoding='utf-8-sig')).get('blender')
        if configured:
            yield configured
    yield shutil.which('blender')
    if os.name == 'nt':
        patterns = [os.path.join(os.environ['ProgramFiles'], 'Blender Foundation', 'Blender*', exe)] if 'ProgramFiles' in os.environ else []
    elif sys.platform == 'darwin':
        patterns = ['/Applications/Blender*.app/Contents/MacOS/blender',
                    '~/Applications/Blender*.app/Contents/MacOS/blender']
    else:
        patterns = ['/usr/bin/blender', '/opt/blender*/blender', '/snap/bin/blender', '/usr/local/bin/blender']
    for pattern in patterns:
        yield from sorted(glob.glob(os.path.expanduser(pattern)), reverse=True)
    for folder in extra:
        yield Path(folder) / exe
        yield from sorted(Path(folder).glob('blender*/' + exe), reverse=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender')
    p.add_argument('--profile')
    p.add_argument('--portable', action='append', default=[])
    a = p.parse_args()
    seen = set()
    for path in candidates(a.blender, a.profile, a.portable):
        if not path or str(path) in seen:
            continue
        seen.add(str(path))
        path = Path(path).expanduser().absolute()
        if not path.is_file():
            print('Missing:', path, file=sys.stderr)
            continue
        try:
            r = subprocess.run([str(path), '-b', '--factory-startup', '--disable-autoexec',
                                '--python-exit-code', '1', '--python-expr',
                                "import bpy,sys; bpy.context.scene.render.engine='CYCLES'; "
                                "print('OPTICS_RUNTIME',bpy.app.version_string,sys.version.split()[0])"],
                               capture_output=True, timeout=90)
            line = next((x for x in r.stdout.splitlines() if x.startswith(b'OPTICS_RUNTIME ')), None)
            if not r.returncode and line:
                print(line.decode(), file=sys.stderr)
                print(path)
                return
            print('Unusable:', path, r.returncode, r.stderr[-400:], file=sys.stderr)
        except (OSError, subprocess.TimeoutExpired) as error:
            print('Cannot start:', path, error, file=sys.stderr)
    sys.exit('No verified Blender. Ask before installing: https://www.blender.org/download/lts/')


if __name__ == '__main__':
    main()
