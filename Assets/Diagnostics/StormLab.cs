using UnityEngine;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

// Reproducible release-player benchmark in the StormLab scene.
// The player and seven rivals use real simulation, paint, action and presentation code.
[DefaultExecutionOrder(-500)]
public sealed class StormLab : MonoBehaviour {
    static readonly CultureInfo Numeric=CultureInfo.InvariantCulture;
    readonly double[] times=new double[64000],deltas=new double[64000],gpu=new double[64000],cpu=new double[64000],main=new double[64000];
    readonly FrameTiming[] last=new FrameTiming[1];
    public bool burst;
    Drift game;
    bool specials;
    double start,previous,next;
    int n,cycles,fullWaves,gpuCount,collectionStart;
    int height;
    string prefix;
    Camera lens;
    FrameGrab capture;
    void Awake() {
        game=GetComponent<Drift>();game.lab=this;
        specials=RunCheck.Arg("-jdStress","1")!="0";
        prefix=RunCheck.Arg("-jdRound");
        height=Mathf.Clamp(int.Parse(RunCheck.Arg("-jdHeight","1080")),360,2160);
    }
    IEnumerator Start() {
        yield return null;
        lens=Camera.main;
        QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;
        UnityEngine.Random.InitState(92827);
        if(prefix!=null) {
            capture=gameObject.AddComponent<FrameGrab>();
            capture.Setup(lens,height*16/9,height);capture.verifyGpu=RunCheck.Arg("-jdSync","1")=="1";
        }
        for(int i=0;i<game.crew.Count;i++) {
            var p=game.crew[i];
            p.Warp(new Vector3((i/2-1.5f)*2.54f,.035f,i%2==0?-4.82f:4.82f));
            p.shield=10000;
        }
        game.remaining=.01f;
        yield return new WaitForSecondsRealtime(4.7f);
        int runs=Mathf.Clamp(int.Parse(RunCheck.Arg("-jdRuns","3")),1,12);
        double seconds=Math.Clamp(double.Parse(RunCheck.Arg("-jdSpan","12"),Numeric),3,180);
        for(int run=0;run<runs;run++) {
            n=gpuCount=fullWaves=cycles=0;next=0;
            if(capture) capture.verified=capture.failed=capture.different=0;
            collectionStart=GC.CollectionCount(0);
            start=previous=Time.realtimeSinceStartupAsDouble;
            while(Time.realtimeSinceStartupAsDouble-start<seconds && n<times.Length) {
                yield return null;
                double now=Time.realtimeSinceStartupAsDouble;
                times[n]=now-start;deltas[n]=(now-previous)*1000;previous=now;
                if(FrameTimingManager.GetLatestTimings(1,last)>0) {
                    cpu[n]=last[0].cpuFrameTime;main[n]=last[0].cpuMainThreadFrameTime;
                    if(last[0].gpuFrameTime>0) gpu[gpuCount++]=last[0].gpuFrameTime;
                }
                n++;
            }
            start=0;
            Summary(run);
            yield return new WaitForSecondsRealtime(.45f);
        }
        if(capture) {
            yield return new WaitUntil(()=>!specials || burst);
            yield return new WaitForSecondsRealtime(.47f);
            capture.verifyGpu=false;
            capture.Grab(prefix+"-end.png");yield return new WaitUntil(()=>!capture.saving);
            Application.Quit();
        } else Debug.Log("DRIFT StormLab completed. Leave Play Mode to close.");
    }
    void Update() {
        if(!game || game.phase!=Phase.Live) return;
        FrameTimingManager.CaptureFrameTimings();
        double now=Time.realtimeSinceStartupAsDouble;
        burst=specials && now>=next;
        if(burst) {next=now+1.96;if(start!=0) cycles++;}
    }
    public Orders Sample(Pilot p) {
        p.shield=1000;p.tank=100;
        if(burst) {
            p.meter=1;
            if(start!=0) fullWaves++;
        }
        float direction=(p.team==1?0:180)+Mathf.Sin(Time.time*1.7f+p.id)*32;
        p.yaw=direction;p.pitch=12+9*Mathf.Cos(Time.time*1.36f+p.id);
        return new Orders{shoot=true,special=burst};
    }
    public void View(Camera cam) {
        var eye=new Vector3(3.7f,7.33f,-14);
        cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(Vector3.up*1.24f-eye));
        cam.fieldOfView=54;
    }
    static double P(double[] data,int count,double fraction)=>count==0?0:data[Math.Min(count-1,(int)(count*fraction))];
    void Summary(int run) {
        const double budget60=1000.0/60;
        int floor=10000,head=0,over=0,over60=0,slow=0;
        double budget=specials?20:budget60; // Keep the original over field comparable with earlier runs.
        for(int i=0;i<n;i++) {
            if(deltas[i]>budget) over++;
            if(deltas[i]>budget60) over60++;
            if(deltas[i]>33.33) slow++;
            while(times[i]-times[head]>1) head++;
            if(times[i]>=1) floor=Math.Min(floor,i-head+1);
        }
        int collections=GC.CollectionCount(0)-collectionStart;
        if(capture && capture.verifyGpu) {
            Debug.Log($"DRIFT frames checked={capture.verified} errors={capture.failed} pixelChanges={capture.different}");
            if(Math.Abs(capture.verified-n)>2 || capture.failed!=0 || capture.different<2) Debug.LogError("GPU sample invalid");
        }
        if(prefix!=null) using(var f=new StreamWriter(prefix+"-frames-"+run+".csv")) {
            f.WriteLine("seconds,frame_ms,cpu_ms,main_ms");
            for(int i=0;i<n;i++) f.WriteLine(string.Format(Numeric,"{0:F6},{1:F4},{2:F4},{3:F4}",times[i],deltas[i],cpu[i],main[i]));
        }
        Array.Sort(deltas,0,n);Array.Sort(gpu,0,gpuCount);Array.Sort(cpu,0,n);Array.Sort(main,0,n);
        double elapsed=times[n-1];
        var target=lens?lens.targetTexture:null;
        string renderPath=target?"offscreen":(lens?"backbuffer":"none");
        int outputWidth=target?target.width:(lens?Screen.width:0);
        int outputHeight=target?target.height:(lens?Screen.height:0);
        Debug.Log(FormattableString.Invariant($"RESULT STORM run={run+1} height={height} fx={specials} pilots={game.crew.Count} waves={cycles} uses={fullWaves} frames={n} fps={n/elapsed:F2} low1s={floor} avg={elapsed*1000/n:F2} p95={P(deltas,n,.95):F2} p99={P(deltas,n,.99):F2} max={deltas[n-1]:F2} over={over} slow={slow} gc={collections} timing={gpuCount} cpu95={P(cpu,n,.95):F2} main95={P(main,n,.95):F2} gpu95={P(gpu,gpuCount,.95):F2} over60={over60} renderPath={renderPath} outputWidth={outputWidth} outputHeight={outputHeight}"));
        if(specials && (cycles<1 || fullWaves!=cycles*8)) Debug.LogError("Incomplete burst series");
    }
}
