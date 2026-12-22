using UnityEngine;
public partial class Drift {
    static readonly string[] arenas={"SunPier","Atrium","Station","Works"};
    static readonly string[] voyages={"Shoal","Wharf","Reef","Signal","Wreck","Boss"};
    string cue;
    AudioSource song,fade;

    string NextSong() {
        if(!InMatch) {
            if(Shown is Page.Style or Page.Kit) return "Practice";
            if(page==Page.Credits) return "Finale";
            if(page is Page.Chart or Page.Workshop or Page.Brief or Page.HowTo) return "Chart";
            return Online || page is Page.Room or Page.Connect or Page.Join or Page.Browse or Page.Sync ? "Jetty":"Foam";
        }
        if(phase==Phase.Score) {
            if(AtSea) return !escaped?"Retry":chosen==Logbook.Count-1?"Finale":"Victory";
            int lead=RelativeScore(me?.team??1);
            return lead==0?"Jetty":Spectating || lead>0?"Victory":"Retry";
        }
        if(AtSea) return voyages[chosen];
        if(practice) return "Practice";
        if(phase==Phase.End && cue!=null) return cue;
        if(phase==Phase.Live && remaining<=Mathf.Min(60,cfg.duration*.5f)) return "Surge";
        return arenas[Mathf.Clamp(mapIndex,0,arenas.Length-1)];
    }

    void ScoreMusic() {
        if(Application.isBatchMode) return;
        string next=NextSong();
        if(next!=cue) {
            cue=next;
            if(!song) {song=gameObject.AddComponent<AudioSource>();fade=gameObject.AddComponent<AudioSource>();}
            (song,fade)=(fade,song);
            song.Stop();
            var clip=Resources.Load<AudioClip>("Music/Flow/"+next);
            if(!clip) {
                string fallback=InMatch?(phase==Phase.Score?"Finish":AtSea?"Jetty":next=="Surge"?"Surge":"Splash"):Online?"Jetty":"Foam";
                clip=Resources.Load<AudioClip>("Music/"+fallback);
            }
            song.clip=clip;
            song.volume=0;
            song.loop=next!="Finale";
            if(clip) song.Play();
        }
        // Plugging in headphones stops every source.
        if(song.clip && song.loop && !song.isPlaying) song.Play();
        float gain=Mathf.Pow(prefs.music/10f,2)*(overlay==Page.None?.48f:.26f);
        song.volume=Mathf.MoveTowards(song.volume,gain,Time.unscaledDeltaTime*.6f);
        fade.volume=Mathf.MoveTowards(fade.volume,0,Time.unscaledDeltaTime*.71f);
        if(fade.volume==0 && fade.clip) {fade.Stop();fade.clip=null;}
    }
}
