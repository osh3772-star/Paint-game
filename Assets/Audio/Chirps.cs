using UnityEngine;
public enum Cue { Spray, Plop, Dive, Hit, Out, Clock, End, Button, Alert, Step, Flow, BossWarn, Blast, Pickup, Heal, Gadget, Ready, Exit, Vault, Upgrade }
public sealed class Chirps {
    readonly AudioSource[] sources=new AudioSource[32];
    readonly AudioClip[] clips=new AudioClip[(int)Cue.Upgrade+1];
    int index;
    public float sfx=.75f,menu=.78f;
    public Chirps(Transform parent) {
        if(Application.isBatchMode) return;
        for(int i=0;i<sources.Length;i++) {
            var g=new GameObject("Voice "+i);
            g.transform.SetParent(parent,false);
            var v=sources[i]=g.AddComponent<AudioSource>();
            v.rolloffMode=AudioRolloffMode.Linear;v.minDistance=1;v.maxDistance=25;
            v.dopplerLevel=0;
        }
        for(int i=0;i<clips.Length;i++) clips[i]=Resources.Load<AudioClip>("FlowFX/"+(Cue)i);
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
    public void Play(Cue cue,Vector3? point=null,float gain=1) {
        if(!sources[0]) return;
        var v=sources[index++%sources.Length];v.Stop();
        v.spatialBlend=point.HasValue?1:0;
        v.transform.position=point??Vector3.zero;
        v.pitch=cue>=Cue.Clock?1:Random.Range(.92f,1.07f);
        var bus=cue==Cue.Button||cue==Cue.Alert||cue==Cue.Clock?menu:sfx;
        v.volume=gain*bus*bus;v.clip=clips[(int)cue]??clips[(int)Cue.Alert];v.Play();
    }
    readonly System.Collections.Generic.List<AudioClip> generated=new();
    public void Dispose() {foreach(var clip in generated) if(clip) Object.Destroy(clip);}
}
