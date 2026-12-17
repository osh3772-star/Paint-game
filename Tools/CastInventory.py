import hashlib,json
from pathlib import Path
rows=[]
for group,local in [('Characters/originals','Original'),('Weapons','Weapons'),('Parts','Parts')]:
    for p in sorted(Path('..',group).glob('*.glb')):
        q=Path('IncomingCrew',local,p.name)
        if group=='Parts' and Path('IncomingCrew/Parts2',p.name).is_file():q=Path('IncomingCrew/Parts2',p.name)
        def sha(f):
            return hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else ''
        stamp=sha(p)
        rows.append(dict(source=p.as_posix(),sha256=stamp,staged=q.as_posix(),match=stamp==sha(q)))
failed=[r['source'] for r in rows if not r['match']]
print(len(rows),failed)
if failed or len(rows)!=34:raise SystemExit('Reconcile supplier files with staged copies before regenerating.')
Path('Art/Cast').mkdir(exist_ok=True,parents=True)
Path('Art/Cast/Sources.json').write_text(json.dumps(rows,indent=2))
