"""Build offline listening page and verified archives after running FlowMaster.py."""
import hashlib,json,zipfile
from FlowMaster import songs,delivery,album,read
from pathlib import Path
import numpy as np

def clock(t):
    m,s=divmod(round(t),60)
    return f'{m:02d}:{s:02d}'

tracks=[]
hashes=set()
lines=['# 항구 리그 · 사라진 항로','', 'Google Flow Music에서 생성한 개인 프로젝트용 음악입니다. Listen.html에서 게임용 편집본을 듣습니다. 전체판의 Original 폴더에는 원본 WAV가 있습니다.','',
       '게임용은 48 kHz 스테레오 OGG입니다. 엔딩은 한 번 재생하며 나머지는 반복 경계를 교차 편집했습니다. 짧은 대전에서는 남은 시간이 전체의 절반일 때부터 막판 곡을 재생합니다. 무승부에는 작전 부두를 사용합니다.','',
       '| # | 곡명 | 장면 | 파일 | 원본 | 게임용 | LUFS | dBTP |','|---|---|---|---|---:|---:|---:|---:|']
for n,s in enumerate(songs,1):
    k=s['id']
    ogg=album/(k+'.ogg')
    raw=delivery/'Original'/(k+'.wav')
    d=json.loads(ogg.with_suffix('.json').read_text())
    for f in (ogg,raw):
        h=hashlib.sha256(f.read_bytes()).digest()
        assert h not in hashes,k
        hashes.add(h)
    data=read(ogg)
    assert abs(len(data)/48000-d['length'])<.02 and np.isfinite(data).all()
    assert d['peak']<0 and -24<d['LUFS']<-14 and (k!='Surge' or d['length']>=60),k
    assert np.min(np.std(data,axis=0))>.001,k
    del data
    tracks.append({**{x:s[x] for x in ['id','title','name','scene']},**d})
    lines.append(f"| {n:02} | {s['title']} · {s['name']} | {s['scene']} | {k}.ogg | {clock(d['raw'])} | {clock(d['length'])} | {d['LUFS']} | {d['peak']} |")
total=clock(sum(t['length'] for t in tracks))
duration=clock(sum(t['raw'] for t in tracks))
lines.insert(2,f'총 {len(tracks)}곡 · 원본 {duration} · 게임용 {total}\n')
bonus=delivery/'Original/WharfAlt.wav'
if bonus.exists():
    assert hashlib.sha256(bonus.read_bytes()).digest() not in hashes
    lines.append('\n전체판 보너스 · 철새의 발자국 다른 연주 (Original/WharfAlt.wav) · '+clock(len(read(bonus))/48000)+' · 본편 18곡 집계에서 제외')
notes=delivery/'곡목.md'
notes.write_text('\n'.join(lines)+'\n',encoding='utf8')
page=Path(__file__).with_name('FlowPlayer.html').read_text(encoding='utf8')
page=page.replace('/*TRACKS*/',json.dumps(tracks,ensure_ascii=False)).replace('TOTAL_TIME',total)
(delivery/'Listen.html').write_text(page,encoding='utf8')
for full in [False,True]:
    dest=delivery.parent/('FlowOST.zip' if full else 'FlowOST-Game.zip')
    with zipfile.ZipFile(dest,'w') as z:
        z.writestr('Listen.html',page if full else page.replace('const originals=true','const originals=false'))
        if full and bonus.exists():z.write(bonus,'Original/WharfAlt.wav')
        z.write(notes,notes.name)
        for t in tracks:
            for sub,ext in [('Game','ogg'),('Original','wav')][:2 if full else 1]:
                path=sub+'/'+t['id']+'.'+ext
                z.write(delivery/path,path)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        print(dest.name,len(z.namelist()),round(dest.stat().st_size/1048576,1),'MiB')
print(lines[2],min(t['LUFS'] for t in tracks),max(t['LUFS'] for t in tracks),max(t['peak'] for t in tracks))
