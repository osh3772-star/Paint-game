using System.Collections;
using UnityEngine;

// What really reaches the speakers: buffer, music, and the delay and level of every sound. Needs a window.
// JellyDrift.exe -jdRound x -jdReview sound
public partial class Drift {
    public IEnumerator SoundReview() {
        var data=new float[1024];
        float Level() {
            float top=0;
            for(int c=0;c<2;c++) {AudioListener.GetOutputData(data,c);foreach(float v in data) top=Mathf.Max(top,Mathf.Abs(v));}
            return top/AudioListener.volume;
        }
        AudioListener.volume=.3f;
        float loud=0,t;
        for(t=0;t<4;t+=Time.unscaledDeltaTime) {yield return null;loud=Mathf.Max(loud,Level());}
        var device=AudioSettings.GetConfiguration();
        Debug.Log($"RESULT SOUND buffer={device.dspBufferSize} rate={AudioSettings.outputSampleRate} song={cue} playing={song && song.isPlaying} level={loud:F3}");
        prefs.music=0;
        yield return new WaitForSecondsRealtime(1.2f);
        int mute=0;
        for(int i=0;i<=(int)Cue.Upgrade+1+Chirps.Cast;i++) {
            int tool=i-(int)Cue.Upgrade-1;
            float start=Time.realtimeSinceStartup,first=-1,top=0;
            if(tool<0) audioBank.Play((Cue)i);else audioBank.Play(Cue.Spray,null,1,Chirps.Shot(tool));
            while(Time.realtimeSinceStartup-start<.3f) {
                yield return null;
                float now=Level();top=Mathf.Max(top,now);
                if(first<0 && now>.004f) first=Time.realtimeSinceStartup-start;
            }
            if(top<.01f) mute++;
            Debug.Log($"SOUND {(tool<0?((Cue)i).ToString():"tool "+tool)} after {first*1000:F0} ms level {top:F3}");
            for(t=0;t<1.2f && Level()>.002f;t+=Time.unscaledDeltaTime) yield return null;
        }
        Debug.Log("RESULT SOUND silent="+mute);
        Application.Quit();
    }
}
