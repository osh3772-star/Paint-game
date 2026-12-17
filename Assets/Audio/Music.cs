using UnityEngine;
public partial class Drift {
    string cue;
    AudioSource song,fade;
    void ScoreMusic() {
        if(Application.isBatchMode) return;
        string next=InMatch?phase==Phase.Score?"Finish":AtSea?(chosen==5?"Surge":"Jetty"):!practice && remaining<=60 && phase==Phase.Live?"Surge":"Splash":
            Online?"Jetty":"Foam";
        if(next!=cue) {
            cue=next;
            if(!song) {song=gameObject.AddComponent<AudioSource>();fade=gameObject.AddComponent<AudioSource>();}
            (song,fade)=(fade,song);
            song.Stop();song.clip=Resources.Load<AudioClip>("Music/"+next);song.volume=0;song.loop=true;song.Play();
        }
        float gain=Mathf.Pow(prefs.music/10f,2)*(overlay==Page.None?.48f:.26f);
        song.volume=Mathf.MoveTowards(song.volume,gain,Time.unscaledDeltaTime*.6f);
        fade.volume=Mathf.MoveTowards(fade.volume,0,Time.unscaledDeltaTime*.71f);
        if(fade.volume==0 && fade.isPlaying) fade.Stop();
    }
}
