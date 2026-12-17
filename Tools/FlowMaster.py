"""Import a private Flow Music WAV delivery as loop-friendly game cues. Originals stay in Builds."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess as sp,math,re,sys
import numpy as np
base=Path(__file__).resolve().parents[1]
delivery=base/'Builds/FlowOST'
album=delivery/'Game'
album.mkdir(exist_ok=True,parents=True)
songs=json.loads((base/'Tools/FlowScore.json').read_text(encoding='utf-8-sig'))
rate=48000
def read(f):
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a:0','-f','f32le','-ar',str(rate),'-ac','2','-'])
    return np.frombuffer(raw,dtype='<f4').reshape(-1,2)
def levels(f):
    out=sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(f),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode('utf8','replace')
    return [float(re.findall(k+r':\s*(-?[\d.]+)',out)[-1]) for k in ('I','Peak')]
def process(song):
    key=song['id']
    src=delivery/'Original'/(key+'.wav')
    dst=album/(key+'.ogg')
    info=album/(key+'.json')
    if not src.exists():return
    if info.exists() and dst.exists() and min(dst.stat().st_mtime,info.stat().st_mtime)>max(src.stat().st_mtime,Path(__file__).stat().st_mtime):return
    a=read(src)
    raw=len(a)/rate
    if raw<15 or not np.isfinite(a).all():raise ValueError(key)
    rms=np.sqrt((a[:len(a)//960*960].reshape(-1,1920)**2).mean(axis=1))
    live=np.where(rms>max(.0005,np.percentile(rms,80)*.043))[0]
    start=max(0,(live[0]-1)*960);end=min(len(a),(live[-1]+2)*960)
    a=a[start:end].copy()
    if key!='Finale':
        # Circular overlap-add, with a short transition spanning both sides of the cut.
        n=min(int(.48*rate),len(a)//12)
        curve=np.linspace(0,math.pi/2,n,dtype=np.float32)[:,None]
        join=a[-n:]*np.cos(curve)+a[:n]*np.sin(curve)
        a=np.concatenate([join[n//2:],a[n:-n],join[:n//2]])
    else:
        a[-rate:]*=np.linspace(1,0,rate,dtype=np.float32)[:,None]
    lufs,peak=levels(src)
    gain=min(-17.5-lufs,-1.75-peak,-2-20*math.log10(max(.001,float(np.max(np.abs(a))))))
    a*=10**(gain/20)
    sp.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','libvorbis','-q:a','5','-metadata','title='+song['name'],str(dst)],input=a.tobytes(),check=True)
    del a
    b=read(dst)
    seconds=len(b)/rate
    measured,truepeak=levels(dst)
    seam=float(np.max(abs(b[0]-b[-1])))
    result=dict(raw=round(raw,2),length=round(seconds,2),LUFS=measured,peak=truepeak,seam=round(seam,5))
    print(key,result,flush=True)
    if not (-28<measured<-12 and truepeak<0 and seconds>14 and abs(raw-seconds)<10):raise RuntimeError(key)
    info.write_text(json.dumps(result),encoding='utf8')
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(process,songs))
