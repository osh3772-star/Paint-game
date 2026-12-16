using UnityEngine;
using System;
public partial class Drift {
    bool reported;
    float nextReady,peak;
    int samples,roundIndex;
    void DriveTest(float dt) {
        if(reported) return;
        if(link.error!=null) {Debug.LogError(link.error);PeerCheck.Exit(2);return;}
        NetworkTick(dt);
        if(page==Page.Room && link.local>=0 && Time.realtimeSinceStartup>nextReady) {
            nextReady=Time.realtimeSinceStartup+1;
            if(Host && link.total==PeerCheck.Count && Startable()) {
                cfg.duration=float.Parse(RunCheck.Arg("-jdDuration","180"),System.Globalization.CultureInfo.InvariantCulture);
                BeginMatch();
            } else if(!Host && !link.seats[link.local].ready) link.Write(Op.Ready,w=>w.Write(true));
        }
        if(page!=Page.Play) return;
        if(samples==0 && phase==Phase.Live) Debug.Log("DRIFT playing seats "+crew.Count);
        if(phase==Phase.Live) {
            var o=Dummy(me);
            if(RunCheck.Arg("-jdMix")=="1") {
                if(cfg.kits[me.kit].wind>0) o.shoot=(remaining%1.8f)>.57f;
                o.special=me.meter>=1;o.sub=(samples%785==0);o.ping=samples%623==0?2:0;
            }
            forced=o;
            peak=Mathf.Max(peak,link.kbps);
            samples++;
        }
        if(phase==Phase.Score) Report();
    }
    async void Report() {
        reported=true;
        uint hash=2166136261;
        unchecked {foreach(var c in field.cells) hash=(hash^c)*16777619;}
        string result=$"RESULT {crew.Count} {field.count[1]} {field.count[2]} {hash:X8}";
        foreach(var p in crew) result+=$" {p.id}:{p.points}/{p.outs}/{p.downs}";
        Debug.Log($"DRIFT ticks={samples} peak={peak} ping={link.Rtt} local={link.local}");
        if(++roundIndex<int.Parse(RunCheck.Arg("-jdRounds","1"))) {
            Debug.Log(result.Replace("RESULT","REPLAY"));
            if(Host) {await System.Threading.Tasks.Task.Delay(750);LobbyAgain();}
            else while(page!=Page.Room && link.error==null && this) {link.Tick();await System.Threading.Tasks.Task.Yield();}
            reported=false;samples=0;nextReady=0;return;
        }
        Debug.Log(result);
        if(Host) await System.Threading.Tasks.Task.Delay(2600);
        await link.Close();
        PeerCheck.Exit(0);
    }
}
