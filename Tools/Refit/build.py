"""Rebuild the three player rigs, all fitted clothes, hair, accessories and the swim form."""
from argparse import ArgumentParser
from pathlib import Path
import os,shutil,subprocess,sys

def main():
    root=Path(__file__).resolve().parents[2]
    default=os.environ.get('BLENDER_EXE') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--blender',default=default)
    parser.add_argument('--preview',action='store_true',help='Write Art and FBX outputs under QA only')
    args=parser.parse_args()
    editor=shutil.which(args.blender)
    if not editor:parser.error('Blender executable required, use --blender')
    for stage in ['player','hair','clothing','gear','charts']:
        subprocess.run([sys.executable,'Tools/Refit/'+stage+'.py'],cwd=root,check=True)
    cmd=[editor,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
         '-P','Tools/Refit/export.py','--']
    if args.preview:cmd.append('--preview')
    subprocess.run(cmd,cwd=root,check=True)

if __name__=='__main__':main()

