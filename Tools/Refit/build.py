"""Rebuild the fitted characters, squid, hair, clothes, gear and harbor props.

Stage the external source files locally first. Preserve the original names.
  /mnt/data/splatoon-tpose/rigged/*_rigged.fbx -> QA/Tide/VM/
  ~/jd-tide20/output/*.glb                     -> QA/Tide/Raw/

The VM rigs provide body shape and joint guides.
The default faces and hairstyles are built by portrait.py and coiffure.py. Sprint is integrated into each body, with toe weights and
palette variants. Drifter, Cooler and Buoy remain separate world props.
Keep the supplied custom parts in the search paths listed in scan.source.

Inspect the commands without generating files with
    python Tools/Refit/build.py --preview --dry-run
"""
from argparse import ArgumentParser
from pathlib import Path
import os
import shlex
import shutil
import subprocess
import sys

from catalog import models

ROOT = Path(__file__).resolve().parents[2]
BODIES = ('inkling-orange', 'inkling-variant', 'octoling')
HARBOR = ('Drifter', 'Cooler', 'Buoy')


def sources():
    # Raw rig inputs are required even when cached unpacked arrays exist.
    for body in BODIES:
        yield Path('QA/Tide/VM', body + '-body_rigged.fbx')
    for name in ('Sprint', *HARBOR):
        yield Path('QA/Tide/Raw', name + '.glb')


def commands(editor, preview):
    blender = [editor, '-b', '--factory-startup', '--disable-autoexec',
               '--python-exit-code', '1', '-P']
    yield [*blender, 'Tools/Tide/unpack.py']
    # vm_body calls sprint.footwear before saving each rig. It is not a
    # standalone export. The harbor pass bakes its own UVs after charts.
    for stage in ('vm_body', 'hair', 'clothing', 'gear', 'charts'):
        yield [sys.executable, f'Tools/Refit/{stage}.py']
    yield [sys.executable, 'Tools/Refit/harbor.py', *(k + '=0' for k in HARBOR)]
    # Hair and clothes must be exported before the dressed Blender sources.
    # catalog.models omits the harbor props. Include them explicitly.
    exports = dict.fromkeys([*models, *HARBOR])
    flags = ['--preview'] if preview else []
    yield [*blender, 'Tools/Refit/export.py', '--', *flags, *exports]


def main():
    default = os.environ.get('BLENDER_EXE') or shutil.which('blender') or (
        r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
    parser = ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--blender', default=default)
    parser.add_argument('--preview', action='store_true',
                        help='Write Blender sources and Unity assets under QA only')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print the command sequence without running any stages')
    args = parser.parse_args()
    editor = shutil.which(args.blender)
    if not args.dry_run:
        if not editor:
            parser.error('Blender executable required, use --blender')
        missing = [str(p) for p in sources() if not (ROOT / p).is_file()]
        if missing:
            parser.error('Missing VM inputs under the project root. See build.py.\n' +
                         '\n'.join(missing))
    quote = subprocess.list2cmdline if os.name == 'nt' else shlex.join
    for cmd in commands(str(Path(editor).resolve()) if editor else args.blender, args.preview):
        print(quote(cmd), flush=True)
        if not args.dry_run:
            subprocess.run(cmd, cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
