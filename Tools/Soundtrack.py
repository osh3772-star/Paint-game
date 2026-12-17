"""Original loop score. MIDI-style note numbers converted into generated waveforms."""
from pathlib import Path
import subprocess,math
import numpy as np
here=Path(__file__).resolve().parent.parent
music=here/'Assets/Resources/Music'
music.mkdir(parents=True,exist_ok=True)
SR=44100
rng=np.random.default_rng(8321)
tau=math.tau
def hz(n):return 440*2**((n-69)/12)
def synth(label,tempo,chords,motif,intense=0):
    unit=60/tempo/4
    total=round(16*16*unit*SR)
    mix=np.zeros((total,2),np.float32)
    def play(voice,beat,note=60,dur=1,vol=1,pan=0):
        now=int(round(beat*unit*SR))
        length=int(dur*unit*SR)
        t=np.arange(length)/SR
        f=tau*hz(note)
        u=t/dur/unit
        if voice=='kick':
            a=np.sin(tau*(50*t+3.26*(1-np.exp(-53*t))))*np.exp(-13*t)
            a=np.tanh(a*1.7)+rng.normal(0,.052,length)*np.exp(-96*t)
        elif voice=='snare':
            noise=rng.normal(0,.28,length)
            a=(noise+np.sin(tau*t*(191-68*t))*.38*np.exp(-23*t))*np.exp(-13*t)
            a+=np.roll(a,683)*.38+np.roll(a,1056)*.21
        elif voice=='hat':
            s=rng.normal(0,.19,length);a=np.diff(s,prepend=0)*np.exp(-7*u)
        elif voice=='bass':
            v=f*(t+.001*(1-np.exp(-50*t)))
            a=np.tanh(1.45*np.sin(v)+.41*np.sin(2*v)+.29*np.sin(3*v)*np.exp(-12*t))*np.exp(-1.39*u)
        elif voice=='key':
            v=f*t+.034*np.sin(24*t)
            a=(np.sin(v)+.46*np.sin(2*v+.34)+.17*np.sin(3.01*v))*np.exp(-2.1*u)
        elif voice=='lead':
            v=f*t+.053*np.sin(t*30)+.4*(1-np.exp(-95*t))
            a=.63*np.sin(v+.43*np.sin(2*v)*np.exp(-19*t))+.26*np.sin(2.006*v)+.12*np.sin(3*v)
            a*=np.exp(-2.5*u)
        else:
            a=(np.sin(f*t)+.4*np.sin(f*2.02*t)+.14*np.sin(f*3*t))*np.exp(-5*u)
        a*=vol*np.minimum(1,t*440)*np.minimum(1,(1-u)*18)
        wave=np.stack((a*math.sqrt(1-pan),a*math.sqrt(1+pan)),axis=-1)
        def add(at,signal):
            i=at%total;k=min(total-i,len(signal))
            mix[i:i+k]+=signal[:k]
            if k<len(signal):mix[:len(signal)-k]+=signal[k:]
        add(now,wave)
        if voice in ['lead','bell','key']:
            add(now+int(3*unit*SR),wave[:,::-1]*.175)
            add(now+int(6*unit*SR),wave*.083)
    for bar in range(16):
        base=bar*16
        root,third=chords[bar%len(chords)]
        notes=[root+24+x for x in [0,third,7,10 if third==3 else 11,14,19]]
        for tick in ([0,6,10] if intense==0 else [0,3,6,10,14] if intense==1 else [0,4,8,12]):
            play('kick',base+tick,dur=2.6,vol=.53)
        for tick in [4,12]:
            play('snare',base+tick,dur=2.1,vol=.64,pan=-.1)
        for tick in range(0,16,1 if intense==2 or bar%4==3 else 2):
            play('hat',base+tick+.03*(tick%2),dur=1.7 if tick%4==2 else .53,vol=.32 if tick%4==2 else .14,pan=.18 if tick%2 else -.18)
        for tick,add,dur in [(0,0,3),(3.5,12,1.3),(6,0,2),(8.6,7,1.2),(10,12,2.2),(13,7,1.5),(15,0,1)]:
            play('bass',base+tick,root+add,dur,.35)
        for tick in ([0,6,11] if bar%2 else [2,5,10,14]):
            for i in [1,2,3,4]:
                play('key',base+tick+i*.034,notes[i]-12,3.2 if intense==0 else 1.7,.072,(i-2)*.23)
        if bar%8 not in [3,7]:
            for i,tick in enumerate([0,2,3,6,9,10,12,15]):
                n=motif[(i+bar//4)%len(motif)]
                if n<0:continue
                voice='lead' if bar%4!=2 else 'bell'
                play(voice,base+tick,notes[n]-(12 if bar%2 else 0),2.5 if i%3==0 else 1.55,.216,.19*math.cos(i))
        else:
            for i in range(7):play('bell',base+8+i,notes[(6-i)%5],3,.18,(i-3)*.2)
            for tick in [13.5,14,15,15.5]:play('snare',base+tick,dur=.72,vol=.35,pan=.35)
        if intense and 4<=bar<=11:
            for tick in [1,3,7,10,11,14]: play('bell',base+tick,notes[(tick+bar)%4]+12,1.24,.083,-.44)
    mix=np.tanh(mix*1.48)
    mix*=.83/max(.01,abs(mix).max())
    dst=music/(label+'.ogg')
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','libvorbis','-q:a','5',str(dst)],input=mix.tobytes(),check=True)
    print(label,round(total/SR,2),'seconds',round(20*np.log10(np.mean(mix**2)**.5),1),'dB RMS')
synth('Foam',108,[(38,4),(42,3),(35,3),(40,4)],[2,-1,4,3,1,-1,2,-1])
synth('Jetty',121,[(41,4),(40,3),(38,3),(36,4)],[-1,0,2,-1,4,3,-1,1])
synth('Splash',146,[(37,3),(33,4),(40,4),(35,4)],[2,1,-1,4,5,4,2,1],1)
synth('Surge',170,[(38,3),(41,4),(43,3),(36,4)],[5,4,2,3,4,1,2,3],2)
synth('Finish',126,[(36,4),(43,4),(45,3),(41,4)],[0,1,2,4,-1,3,2,-1],1)

