from pathlib import Path
import json,zipfile,shutil
root=Path(__file__).resolve().parents[1]
qa=root/'QA'
out=root/'Builds/Dock'
out.mkdir(exist_ok=True)
items=json.loads((qa/'Dock/DockIndex.json').read_text())['entries']
rig=json.loads((qa/'DockReview/rigs.json').read_text())
labels='방음벽 풍향기 자정온실 정비격납고 조명탑 출격링 스피커 전차 거점깃발 수호자·카리용 항로조각 복어포대 수리가오리 게순찰차 파동드럼 조개방패 청음기 부두외벽 배관 교각 난간 회복캡슐 금고 탈출발판 신호기 드럼통 부표 통발 공구함 등대 산호 크레인 여객선 야자수 바위 난파선'.split()
assert len(items)==len(labels)==36
rows=[]
for item,name in zip(items,labels):
    k=item['id']
    for n in [0,1]:
        f=qa/f"ReviewDock-{k}-{n}.png"
        shutil.copyfile(f,out/f'{k}-{n}.png')
    rows.append(dict(key=k,title=name,near=item['main'],far=item['low'],bones=rig[k].get('bones',0),parts=rig[k].get('moving',[])))
page="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>조선소 · 3D 모델 도감</title>
<style>
*{box-sizing:border-box}body{background:#0d1927;color:#f9f6eb;margin:0 auto;max-width:1350px;padding:4vw;font:15px 'Malgun Gothic',sans-serif}
h1{font-size:clamp(30px,4vw,60px);letter-spacing:-.06em;margin:14px 0}b{font:700 13px monospace;color:#58eaca;letter-spacing:.2em}
nav{display:flex;flex-wrap:wrap;gap:7px;margin:30px 0 18px}button{color:inherit;border:none;background:#243947;padding:10px 15px;border-radius:8px;font:inherit;cursor:pointer}
button:hover,button:focus-visible{outline:2px solid #62ebc8}button.on{background:#62ebc8;color:#102434}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:14px}main button{padding:0 0 16px;background:#192a3c;text-align:left;overflow:hidden}
img{width:100%;display:block}strong,small{display:block;margin:6px 16px}strong{font-size:19px}small,p{color:#b7c9d6;line-height:1.6}
dialog{border:none;border-radius:18px;width:min(92vw,760px);background:#192a3c;color:white;padding:22px}
dialog::backdrop{background:#06101bef}dialog img{width:49%}section{display:flex}a{color:#6ceacc}#close{float:right}em{color:#ffaf71;font-style:normal}
</style>
<b>JELLYDRIFT　/　UNITY 3D</b><h1>항구 리그와 사라진 항로</h1>
<p>모델 36종　·　리그 25개　·　Windows 실행본에서 촬영<br>모델을 선택하면 두 거리에서 사용하는 메시와 움직이는 부품을 볼 수 있습니다.</p>
<nav></nav><main></main>
<dialog><button id="close">닫기 ×</button><h2></h2><section></section><article></article></dialog>
<script>
const data=DATA, $=s=>document.querySelector(s), dialog=$('dialog');
const groups={'전체':'','적과 보스':'BOS ENM','피코 장비':'KIT','탐험 목표':'OBJ COL','경기장':'ARN','부두와 소품':'PRP MOD','해상 배경':'SEA'};
const pic=(d,i)=>'<img src="'+d.key+'-'+i+'.png" alt="'+d.title+(i?' 원거리':' 근거리')+'">';
for(const [label,types] of Object.entries(groups)){
 const btn=document.createElement('button');btn.textContent=label;$('nav').append(btn);
 btn.onclick=()=>{
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b===btn));$('main').replaceChildren();
 for(const d of data.filter(d=>!types||types.includes(d.key.slice(0,3))).sort((a,b)=>Number(b.key.startsWith('BOS'))-Number(a.key.startsWith('BOS')))){
 const card=document.createElement('button');card.innerHTML=pic(d,0)+'<strong>'+d.title+'</strong><small>'+d.key+'　'+(d.bones?'<em>본 '+d.bones+'</em>':'고정')+'</small>';
 card.onclick=()=>{
 $('h2').textContent=d.title;$('section').innerHTML=pic(d,0)+pic(d,1);
 $('article').innerHTML='<p>근거리 '+d.near.toLocaleString()+'개　 /　 원거리 '+d.far.toLocaleString()+'개 삼각형</p>'+(d.bones?'<a href="../../Art/Dock/'+d.key+'.blend">Blender 리그 파일 · 본 '+d.bones+'개</a><p>동작 확인 부품　'+d.parts.join(', ')+'</p>':'고정형 소품');dialog.showModal()};
 $('main').append(card)}
 }}
$('nav button').click();$('#close').onclick=()=>dialog.close();
</script></html>"""
(out/'Index.html').write_text(page.replace('DATA',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
target=out.parent/'DockRigs.zip'
with zipfile.ZipFile(target,'w') as z:
    for f in sorted((root/'Art/Dock').glob('*.blend')):z.write(f,f.name)
with zipfile.ZipFile(target) as z:assert len(z.namelist())==25 and z.testzip() is None
print(len(rows),target.stat().st_size)

