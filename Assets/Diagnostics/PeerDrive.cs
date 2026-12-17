using UnityEngine;
using System;
public partial class Drift {
    bool reported,interrupted;
    int pulses;
    float nextReady,peak;
    int samples,roundIndex;
    void DriveTest(float dt) {
        if(reported) return;
        if(link.error!=null) {
            if(PeerCheck.HostLeave>0 && !Host && link.reason=="end" || PeerCheck.Version==PeerCheck.Index && link.reason=="version") {
                System.IO.File.WriteAllText(PeerCheck.FileName+".event",link.reason);ExpectedExit(link.reason);return;
            }
            if(link.retryable) {Recover();return;}
            Debug.LogError(link.error);PeerCheck.Exit(2);return;
        }
        if(Host && PeerCheck.Version>=0 && System.IO.File.Exists(PeerCheck.FileName+".event")) {ExpectedExit("version rejected");return;}
        NetworkTick(dt);
        if(page==Page.Room && link.local>=0 && Time.realtimeSinceStartup>nextReady) {
            nextReady=Time.realtimeSinceStartup+1;
            if(Host && link.total>=PeerCheck.Count-(roundIndex==0?PeerCheck.Late:0)-(roundIndex>0 && PeerCheck.Drop>0?1:0) && Startable()) {
                cfg.duration=float.Parse(RunCheck.Arg("-jdDuration","180"),System.Globalization.CultureInfo.InvariantCulture);
                BeginMatch();
            } else if(!Host && !link.seats[link.local].ready) link.Write(Op.Ready,w=>w.Write(true));
        }
        if(page!=Page.Play) return;
        if(samples==0 && phase==Phase.Live) {
            Debug.Log($"DRIFT playing seats={crew.Count} local={link.local} spectator={Spectating} time={remaining:F2}");
            if(Host) System.IO.File.WriteAllText(PeerCheck.FileName+".live","live");
        }
        if(phase==Phase.Live) {
            float elapsed=cfg.duration-remaining;
            if(!interrupted && elapsed>5.4f) {
                interrupted=true;
                if(PeerCheck.Index==PeerCheck.Drop) {ExpectedExit("dropped");return;}
                if(PeerCheck.Index==PeerCheck.Break) {
                    link.net.Shutdown();link.Fault("lost",true);Recover();return;
                }
            }
            if(Host && PeerCheck.HostLeave>0 && elapsed>=PeerCheck.HostLeave) {ExpectedExit("host left");return;}
            if(Host && elapsed>=(pulses+1)*60) {
                pulses++;
                Debug.Log($"DRIFT live={elapsed:F1}s seats={link.total} score={field.count[1]}/{field.count[2]} bytes={link.kbps}");
            }
            var o=Spectating?default:Dummy(me);
            if(!Spectating && PeerCheck.Mixed) {
                if(cfg.kits[me.kit].wind>0) o.shoot=(remaining%1.8f)>.57f;
                o.special=me.meter>=1;o.sub=(samples%785==0);o.ping=samples%623==0?2:0;
            }
            forced=o;
            peak=Mathf.Max(peak,link.kbps);
            samples++;
        }
        if(phase==Phase.Score) Report();
    }
    async void ExpectedExit(string outcome) {
        reported=true;
        Debug.Log("EXPECTED "+outcome);
        await link.Close();
        PeerCheck.Exit(0);
    }
    async void Report() {
        reported=true;
        uint hash=2166136261;
        unchecked {foreach(var c in field.cells) hash=(hash^c)*16777619;}
        string result=$"RESULT {crew.Count} {mapIndex}-{(int)activeRule} zone={tally[1]}/{tally[2]} lead={RelativeScore(1)} {field.count[1]} {field.count[2]} {hash:X8}";
        foreach(var p in crew) result+=$" {p.id}:{p.points}/{p.outs}/{p.downs}/{p.assists}/{p.uses}/{(p.left?1:0)}";
        if(PeerCheck.Drop>0 && roundIndex==0 && crew.FindAll(p=>p.left).Count!=1) {
            Debug.LogError("Expected one departed player. Result "+result);PeerCheck.Exit(5);return;
        }
        Debug.Log($"DRIFT ticks={samples} peak={peak} ping={link.Rtt} local={link.local}");
        if(++roundIndex<int.Parse(RunCheck.Arg("-jdRounds","1"))) {
            Debug.Log(result.Replace("RESULT","REPLAY"));
            if(Host) {await System.Threading.Tasks.Task.Delay(750);LobbyAgain();}
            else while(page!=Page.Room && link.error==null && this) {link.Tick();await System.Threading.Tasks.Task.Yield();}
            reported=false;samples=0;pulses=0;nextReady=0;return;
        }
        Debug.Log(result);
        if(Host) await System.Threading.Tasks.Task.Delay(2600);
        await link.Close();
        PeerCheck.Exit(0);
    }
}
