using UnityEngine;
public enum Cue { Spray, Plop, Dive, Hit, Out, Clock, End, Button, Alert, Step, Flow, BossWarn, Blast, Pickup, Heal, Gadget, Ready, Exit, Vault, Upgrade }
public sealed class Chirps {
    readonly AudioSource[] sources=new AudioSource[32];
    readonly AudioClip[] clips=new AudioClip[(int)Cue.Upgrade+1];
    // A pitch of ten and more picks the recording of one tool. It travels through every caller of Cue.Spray.
    static readonly string[] shotNames={"Foghorn","Flick","Rolling","Prism","Pail","Drum","Fanfare","Parasol","Citrus","Brush","Blade",
        "Coral","Slam","Tick","Creak","Thunder","Surge","Whale","Spout","Conch","Rocket","Whirl","Moon",
        "Boing","Stick","Beep","Mist","Guard","Roll","Firework","Cast"};
    public const int Thunder=15,Surge=16,Whale=17,Spout=18,Conch=19,Rocket=20,Whirl=21,Moon=22,Boing=23,Stick=24,Beep=25,Mist=26,Guard=27,Roll=28,Firework=29,Cast=30;
    // Long sounds keep voices of their own, or a busy fight would cut them off.
    readonly AudioSource[] singers=new AudioSource[8];
    int singer;
    readonly AudioClip[] shotClips=new AudioClip[shotNames.Length];
    public static float Shot(int tool,float pitch=1)=>10*(tool+1)+pitch;
    int index;
    public float sfx=.75f,menu=.78f;
    public Chirps(Transform parent) {
        if(Application.isBatchMode) return;
        // The stock buffer puts four or five frames between a shot and its sound.
        var device=AudioSettings.GetConfiguration();
        if(device.dspBufferSize>512) {device.dspBufferSize=512;AudioSettings.Reset(device);}
        AudioSource Mouth(string name,float far) {
            var g=new GameObject(name);
            g.transform.SetParent(parent,false);
            var v=g.AddComponent<AudioSource>();
            v.rolloffMode=AudioRolloffMode.Linear;v.minDistance=1;v.maxDistance=far;
            v.dopplerLevel=0;
            return v;
        }
        for(int i=0;i<sources.Length;i++) sources[i]=Mouth("Voice "+i,25);
        for(int i=0;i<singers.Length;i++) singers[i]=Mouth("Singer "+i,42);
        for(int i=0;i<clips.Length;i++) clips[i]=Resources.Load<AudioClip>("FlowFX/"+(Cue)i);
        for(int i=0;i<shotClips.Length;i++) shotClips[i]=Resources.Load<AudioClip>("FlowFX/"+shotNames[i]);
        // Load now, or the first shot of each tool stalls its own frame and comes late.
        foreach(var clip in clips) if(clip) clip.LoadAudioData();
        foreach(var clip in shotClips) if(clip) clip.LoadAudioData();
        Shape(Cue.Spray,440,94,.113f,.44f);
        Shape(Cue.Plop,146,430,.13f,.23f);
        Shape(Cue.Dive,630,88,.28f,.28f);
        Shape(Cue.Hit,960,490,.083f,.21f);
        Shape(Cue.Out,122,36,.37f,.61f);
        Shape(Cue.Clock,700,690,.174f,.015f);
        Shape(Cue.End,310,920,.84f,.05f);
        Shape(Cue.Button,598,1030,.093f,.018f);
        Shape(Cue.Alert,730,1460,.345f,.043f);
        Shape(Cue.Step,140,82,.095f,.61f);
        Shape(Cue.Flow,112,260,.156f,.47f);
    }
    void Shape(Cue cue,float start,float end,float length,float noise) {
        if(clips[(int)cue]) return;
        const int sr=24000;
        var data=new float[(int)(length*sr)];
        var random=new System.Random((int)cue);
        float phase=0,lp=0;
        for(int i=0;i<data.Length;i++) {
            float x=(float)i/data.Length;
            phase+=2*Mathf.PI*Mathf.Lerp(end,start,Mathf.Pow(1-x,2))/sr;
            lp=Mathf.Lerp(lp,(float)random.NextDouble()*2-1,.37f);
            data[i]=Mathf.Min(1,i/74f)*Mathf.Pow(1-x,1.8f)*(.26f*Mathf.Sin(phase)*(1-noise)+noise*lp*.62f+.04f*Mathf.Sin(2*phase));
        }
        var clip=clips[(int)cue]=AudioClip.Create(cue.ToString(),data.Length,1,sr,false);
        clip.SetData(data,0);generated.Add(clip);
    }
    public void Sing(int tone,Vector3 at,float gain=1,float pitch=1) {
        if(!sources[0] || !shotClips[tone]) return;
        bool brief=shotClips[tone].length<.6f;
        var v=brief?sources[index++%sources.Length]:singers[singer++%singers.Length];v.Stop();
        v.spatialBlend=1;v.transform.position=at;v.pitch=pitch*Random.Range(.97f,1.03f);
        v.volume=Mathf.Clamp01(gain*sfx*sfx);v.clip=shotClips[tone];v.Play();
    }
    public void Play(Cue cue,Vector3? point=null,float gain=1,float pitch=1) {
        if(!sources[0]) return;
        AudioClip own=null;
        if(pitch>=10) {int tool=(int)(pitch/10);pitch-=10*tool;own=shotClips[tool-1];}
        var v=sources[index++%sources.Length];v.Stop();
        v.spatialBlend=point.HasValue?1:0;
        v.transform.position=point??Vector3.zero;
        v.pitch=pitch*(cue>=Cue.Clock?1:Random.Range(.95f,1.05f));
        var bus=cue==Cue.Button||cue==Cue.Alert||cue==Cue.Clock?menu:sfx;
        v.volume=Mathf.Clamp01(gain*bus*bus);v.clip=own?own:clips[(int)cue]??clips[(int)Cue.Alert];v.Play();
    }
    readonly System.Collections.Generic.List<AudioClip> generated=new();
    public void Dispose() {foreach(var clip in generated) if(clip) Object.Destroy(clip);}
}
