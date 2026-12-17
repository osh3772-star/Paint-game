import numpy as np,subprocess as sp
from pathlib import Path
def read(k):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','Builds/FlowFX/'+k+'.wav','-vn','-ac','1','-ar','24000','-f','f32le','-']),'<f4')
import wave, zipfile
rate=24000
root=Path('Builds/FlowFX')
out=Path('Assets/Resources/FlowFX')
out.mkdir(exist_ok=True)
banks=[read(k) for k in ['Water','Drop','UI','UI2']]
W,D,C,P=range(4)
preview=[]
def cue(name,sec,level,*layers):
 t=np.arange(round(sec*rate))/rate
 y=t*0
 for bank,start,speed,gain,*offset in layers:
  u=t-(offset or [0])[0]
  a=banks[bank]
  v=np.interp((start+speed*u)*rate,np.arange(len(a)),a)
  v=np.diff(v,prepend=v[0])*.45+v*.55
  v*=np.clip(u*700,0,1)*np.exp(-3*np.maximum(u,0)/sec)
  y+=gain*v/max(.001,abs(v).max())
 y-=y.mean()
 y*=np.clip(t*1200,0,1)*np.clip((sec-t)*70,0,1)
 y*=min(level/np.sqrt(np.mean(y*y)),.62/abs(y).max())
 assert np.isfinite(y).all() and np.std(y)>.007
 preview.extend([y,np.zeros(5400)])
 save(out/(name+'.wav'),y)
def save(path,a):
 with wave.open(str(path),'wb') as f:
  f.setparams((1,2,rate,0,'NONE','NONE'))
  f.writeframes((a*32767).astype('<i2').tobytes())
cue('Spray',.115,.034,(W,.913,1.52,1),(P,4.505,1.28,.84))
cue('Plop',.14,.029,(P,4.506,.82,1),(W,1.91,1.7,.68))
cue('Dive',.35,.054,(D,2.15,.92,.8),(W,1.91,.81,1))
cue('Hit',.10,.047,(C,.70,1.8,1),(P,4.966,1.31,.8))
cue('Out',.52,.065,(W,9.902,1.23,1),(D,2.15,.71,.8))
cue('Clock',.17,.048,(P,4.967,1.05,1))
cue('End',1.08,.076,(P,11.15,1.44,1),(D,1.94,.84,.7,.55))
cue('Button',.094,.039,(P,4.965,1.55,1))
cue('Alert',.39,.059,(D,1.943,1,1),(D,1.943,1.34,1,.135))
cue('Step',.11,.022,(C,.701,.65,1),(W,1.915,1.24,.7))
cue('Flow',.19,.024,(W,22.08,1.7,1),(D,1.65,.65,.38))
cue('BossWarn',.47,.056,(W,15.4,1.45,1),(W,15.4,1.18,1,.18))
cue('Blast',.43,.058,(W,17.905,1.8,1),(W,1.92,1.2,.9))
cue('Pickup',.29,.052,(D,1.943,1.24,1),(D,1.943,1.86,.86,.094))
cue('Heal',.44,.054,(P,11.16,1.75,1),(D,1.943,1.1,.7,.23))
cue('Gadget',.32,.055,(D,2.15,1.22,1),(C,.701,.84,.6))
cue('Ready',.48,.056,(P,11.16,2.1,1),(D,1.943,1.55,.9,.26))
cue('Exit',.68,.059,*[(D,1.943,s,1,i*.128) for i,s in enumerate([.85,1.06,1.27,1.7])])
cue('Vault',.55,.058,(C,.702,.73,1),(D,1.943,.74,.9,.15))
cue('Upgrade',.6,.056,(P,11.15,1.88,1),(D,1.943,1.33,1,.36))
save(root/'Preview.wav',np.concatenate(preview))
with zipfile.ZipFile(root.with_suffix('.zip'),'w') as z:
 for f in [*root.glob('*.wav'),*out.glob('*.wav')]:z.write(f,('Game/' if f.parent==out else 'Source/')+f.name)
with zipfile.ZipFile(root.with_suffix('.zip')) as z: assert z.testzip() is None

