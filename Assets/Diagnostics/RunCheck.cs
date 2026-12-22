using System;
using System.Collections;
using UnityEngine;
public sealed class RunCheck : MonoBehaviour {
    static readonly string[] args=Environment.GetCommandLineArgs();
    public static string Arg(string key,string fallback=null) {
        int i=Array.IndexOf(args,key);
        return i>=0 && i+1<args.Length?args[i+1]:fallback;
    }
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch() {
        if(Arg("-jdRound")!=null && Arg("-jdStress")==null) new GameObject("Run check").AddComponent<RunCheck>();
    }
    IEnumerator Start() {
        yield return null;
        var g=FindFirstObjectByType<Drift>();
        var grab=gameObject.AddComponent<FrameGrab>();
        if(Arg("-jdReview")=="sound") {yield return g.SoundReview();yield break;}
        if(Arg("-jdReview")=="5") {
            grab.Setup(Camera.main,800,800);
            yield return g.DockGallery(grab,Arg("-jdRound"));yield break;
        }
        if(Arg("-jdReview")=="gait") {
            grab.Setup(Camera.main,1280,720);
            yield return g.GaitReview(grab,Arg("-jdRound"));yield break;
        }
        if(Arg("-jdReview")=="action") {
            grab.Setup(Camera.main,1280,720);
            yield return g.ActionReview(grab,Arg("-jdRound"));yield break;
        }
        if(Arg("-jdReview")=="ults") {
            grab.Setup(Camera.main,1280,720);
            yield return g.UltReview(grab,Arg("-jdRound"));yield break;
        }
        grab.Setup(Camera.main,1920,1080);
        if(Arg("-jdReview")=="look") {yield return g.LookReview(grab,Arg("-jdRound"));yield break;}
        if(Arg("-jdReview")=="arsenal") {yield return g.ArsenalReview(grab,Arg("-jdRound"));yield break;}
        if(Arg("-jdReview")=="4") {yield return g.LeagueReview(grab,Arg("-jdRound"));yield break;}
        if(Arg("-jdReview")=="6") {yield return g.SkinReview(grab,Arg("-jdRound"));yield break;}
        if(Arg("-jdReview")=="7") {yield return g.SkinQuick(grab,Arg("-jdRound"));yield break;}
        if(Arg("-jdReview")=="2" || Arg("-jdReview")=="3") {
            yield return g.VoyageReview(grab,Arg("-jdRound"),Arg("-jdReview")=="3");
            yield break;
        }
        if(Arg("-jdReview")!=null) {
            yield return g.ScreenReview(grab,Arg("-jdRound"));yield break;
        }
        g.cfg.duration=float.Parse(Arg("-jdDuration","180"),System.Globalization.CultureInfo.InvariantCulture);
        float start=Time.realtimeSinceStartup,begin=start,worst=0;
        int frames=0;
        int index=0;
        while(g.phase!=Phase.Score && Time.realtimeSinceStartup-start<220) {
            if(g.phase==Phase.Live) {
                if(frames==0) begin=Time.realtimeSinceStartup;
                frames++;
                if(frames>90) worst=Mathf.Max(worst,Time.unscaledDeltaTime);
                g.forced=new Orders{shoot=g.me.tank>9,dive=g.me.tank<=9,move=new Vector2(.43f,.63f),look=new Vector2(29*Time.deltaTime,0)};
                if(!grab.saving && index<3 && g.remaining<g.cfg.duration*(.89f-index*.34f))
                    grab.Grab(Arg("-jdRound")+"-"+index+++".png");
            }
            yield return null;
        }
        Debug.Log($"RESULT phase={g.phase} cells={g.field.count[1]}/{g.field.count[2]} frames={frames} fps={frames/(Time.realtimeSinceStartup-begin):F1} max_ms={worst*1000:F2} screen={Screen.width}x{Screen.height}");
        grab.Grab(Arg("-jdRound")+"-end.png");
        yield return new WaitUntil(()=>!grab.saving);
        Application.Quit(g.phase==Phase.Score?0:1);
    }
}
