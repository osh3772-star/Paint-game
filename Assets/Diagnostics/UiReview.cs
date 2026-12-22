using System;
using System.Collections;
using System.Diagnostics;
using UnityEngine;
using UnityEngine.InputSystem;
using Debug=UnityEngine.Debug;

// JellyDrift.exe -jdUi <prefix> -jdSet menus|match|feel|sea|results|cost|stage [-jdSize 1920x1080] [-jdQuality 0|1] [-jdOutcome win|lose|draw] [-jdStage <json>]
public sealed class UiCheck : MonoBehaviour {
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch() {
        if(RunCheck.Arg("-jdUi")!=null) new GameObject("Screen check").AddComponent<UiCheck>();
    }
    IEnumerator Start() {
        yield return null;
        var size=RunCheck.Arg("-jdSize","1920x1080").Split('x');
        var grab=gameObject.AddComponent<FrameGrab>();
        grab.Setup(Camera.main,int.Parse(size[0]),int.Parse(size[1]));
        yield return FindFirstObjectByType<Drift>().UiReview(grab,RunCheck.Arg("-jdUi"),RunCheck.Arg("-jdSet","menus"));
        yield return new WaitUntil(()=>!grab.saving);
        Debug.Log("RESULT UI done");
        Application.Quit(0);
    }
}
public partial class Drift {
    static IEnumerator Until(Func<bool> done,float limit) {
        float end=Time.realtimeSinceStartup+limit;
        while(!done() && Time.realtimeSinceStartup<end) yield return null;
    }
    public IEnumerator UiReview(FrameGrab grab,string prefix,string set) {
        IEnumerator Shot(string label,float wait=.5f) {
            yield return new WaitForSecondsRealtime(wait);
            grab.Grab(prefix+"-"+label+".png");
            yield return new WaitUntil(()=>!grab.saving);
        }
        if(RunCheck.Arg("-jdCalm","0")=="1") prefs.shake=0;
        if(set=="stage") {yield return Staging(grab,prefix);yield break;}
        if(RunCheck.Arg("-jdEnglish")!=null) prefs.english=true;
        if(set=="menus") {
            yield return Shot("title",1);
            Go(Page.Hub);yield return Shot("hub");
            focus=1;yield return Shot("hub2");
            Go(Page.Main);focus=2;yield return Shot("main");
            Go(Page.Main);Choose(Page.Style);yield return Shot("style",1.2f);
            focus=3;prefs.look=Outfit.Read(prefs.look).Cycle(1,2);yield return Shot("style-pop",.12f);yield return Shot("style-hair",1);
            prefs.look=new Outfit(2,0,1,1,0,1,1,0,0,3).Code;yield return Shot("style-dressed",1);
            if(BodyCount()>3) {
                focus=0;prefs.look=new Outfit(3,0,0,0,0,0,0,0).Code;yield return Shot("style-popo",1.4f);
                focus=2;yield return Shot("style-popo-hair",1);
                focus=4;prefs.look=new Outfit(3,0,0,1,1,1,0,0,0,2).Code;yield return Shot("style-popo-hat",1);
            }
            prefs.look=Outfit.First;
            Go(Page.Main);Choose(Page.Kit);yield return Shot("kit",1);
            prefs.kit=3;focus=6;yield return Shot("kit3",1);prefs.kit=0;
            Go(Page.Main);Go(Page.Solo);yield return Shot("solo");
            Go(Page.Setup);yield return Shot("setup");
            Go(Page.Main);OpenSettings();yield return Shot("settings");
            tab=1;focus=3;yield return Shot("display");
            tab=2;yield return Shot("audio");
            tab=3;yield return Shot("keys");
            Go(Page.Main);Edit(L("이름","Name"),"Ink",12,_=>{});yield return Shot("keyboard");
            Go(Page.Main);Alert(L("목록을 불러오지 못했습니다.","Room list unavailable."));yield return Shot("message");
            Go(Page.Credits);yield return Shot("credits");
            Go(Page.Journal);yield return Shot("journal");
            Go(Page.Chart);yield return Shot("chart");
            Go(Page.Brief);yield return Shot("brief");
            Go(Page.Main);
            yield return new WaitForSecondsRealtime(.6f);
            curtain.hold=true;curtain.Go(()=>{});yield return Shot("wipe",.05f);yield return Shot("loading",.5f);curtain.hold=false;
            yield return Shot("reveal",.05f);yield return Until(()=>!curtain.Busy,3);
            yield break;
        }
        rule=(Rule)int.Parse(RunCheck.Arg("-jdRule","0"));mapIndex=int.Parse(RunCheck.Arg("-jdMap","0"));
        if(set=="match") {
            practice=soloTest=false;LocalGame();invulnerable=true;
            yield return Shot("lineup",.7f);
            yield return Until(()=>phase==Phase.Countdown && remaining<1.6f,6);yield return Shot("count",.05f);
            yield return Until(()=>phase==Phase.Live,8);yield return Shot("go",.12f);
            forced=new Orders{shoot=true,move=Vector2.up};
            yield return new WaitForSeconds(3);
            me.meter=.4f;me.tank=61;yield return Shot("play",.3f);
            var foe=crew.Find(p=>p.team!=me.team && p.Alive);
            if(foe!=null) Out(foe,me);yield return Shot("kill",.12f);
            foe=crew.Find(p=>p.team!=me.team && p.Alive);
            if(foe!=null) Out(foe,me);
            var mate=crew.Find(p=>p.team==me.team && p!=me && p.Alive);
            if(mate!=null) Out(mate,crew.Find(p=>p.team!=me.team));
            foreach(var p in crew) if(p.team==me.team && p!=me && p!=mate) {p.meter=1;break;}
            yield return Shot("kill2",.22f);
            Announce(L("마지막 1분","Last minute"),1.6f);yield return Shot("minute",.3f);
            me.meter=1;yield return Shot("ready",.6f);
            forced=new Orders{move=Vector2.up};me.tank=1;yield return Shot("low",.1f);
            invulnerable=false;me.hp=34;me.hurt=5;yield return Shot("hurt",.12f);
            foe=crew.Find(p=>p.team!=me.team && p.Alive);
            Out(me,foe);yield return Shot("out",.15f);yield return Shot("respawn",1.2f);
            yield return Until(()=>me.Alive,6);
            forced=new Orders{shoot=true};remaining=8.9f;yield return Shot("rush",.15f);
            Go(Page.Pause);yield return Shot("pause");Go(Page.None);
            yield break;
        }
        if(set=="feel") {yield return Moments(prefix);yield break;}
        if(set=="sea") {
            chosen=mapIndex;Embark();
            yield return Until(()=>me!=null && !curtain.Busy && phase==Phase.Live,14);
            forced=new Orders{};yield return Shot("start",.8f);
            var guard=sentries[0].p;me.shield=0;
            guard.Warp(me.Pos+me.Facing*Vector3.forward*6+Vector3.up*.2f);yield return null;
            Hurt(guard,me,30);yield return Shot("hit",0);
            Hurt(me,guard,20);yield return Shot("hurt",0);
            me.tank=1;yield return Shot("low",.3f);
            me.tank=80;me.meter=1;yield return Shot("ready",.9f);
            me.shield=0;Hurt(me,guard,999);yield return Shot("out",.1f);
            yield return Until(()=>me.Alive,9);yield return Shot("back",.4f);
            forced=null;yield break;
        }
        if(set=="cost") {
            practice=soloTest=false;LocalGame();invulnerable=true;
            yield return Until(()=>phase==Phase.Live,10);
            forced=new Orders{shoot=true,move=Vector2.up};
            yield return new WaitForSeconds(2);
            long draw=0,build=0,bytes=0;int frames=0,counted=0;
            var watch=new Stopwatch();
            while(frames<600) {
                yield return new WaitForEndOfFrame();
                me.tank=Mathf.Max(me.tank,20);
                int runs=GC.CollectionCount(0);long before=GC.GetTotalMemory(false);
                watch.Restart();
                ui.Begin();DrawHUD();ui.End();
                draw+=watch.ElapsedTicks;
                long used=GC.GetTotalMemory(false)-before;
                if(GC.CollectionCount(0)==runs && used>=0) {bytes+=used;counted++;}
                watch.Restart();Canvas.ForceUpdateCanvases();build+=watch.ElapsedTicks;
                frames++;
            }
            double ms=1000.0/Stopwatch.Frequency/frames;
            Debug.Log($"RESULT HUD draw={draw*ms:F3} ms rebuild={build*ms:F3} ms alloc={bytes/(1024f*Mathf.Max(1,counted)):F1} KB per frame over {frames}");
            yield break;
        }
        string outcome=RunCheck.Arg("-jdOutcome","win");
        practice=soloTest=false;LocalGame();
        yield return Until(()=>phase==Phase.Live,12);
        forced=new Orders{shoot=true,move=Vector2.up};
        yield return new WaitForSeconds(3);
        forced=null;
        if(outcome!="draw") {
            int side=outcome=="lose"?3-me.team:me.team;
            foreach(var f in field.faces) for(float u=.1f;u<.9f;u+=.2f) for(float v=.1f;v<.9f;v+=.25f) field.Splat(f,f.Point(f.w*u,f.h*v),v<.5f?side:v<.7f?3-side:side,2.1f);
            tally[side]=74;tally[3-side]=41;
        }
        int n=0;
        foreach(var p in crew) {p.points+=2400+n*1777%9000;p.outs=(n*3+2)%8;p.assists=(n*5+1)%6;p.uses=(n+1)%4;n++;}
        remaining=.05f;
        yield return Until(()=>phase==Phase.End,4);yield return Shot("timeup",.6f);
        yield return Until(()=>phase==Phase.Score,8);
        float[] at={.15f,.5f,.9f,1.3f,1.7f,2.1f,2.6f};
        foreach(float t in at) {
            yield return Until(()=>PhaseAge>=t,4);
            yield return Shot($"score{Mathf.RoundToInt(t*100):D3}",0);
        }
        yield return Shot("score",1);
    }

    // Strips of real 60 fps frames around each thing a player should feel. File names end in the age in ms.
    IEnumerator Moments(string prefix) {
        Application.targetFrameRate=60;
        practice=soloTest=false;LocalGame();invulnerable=true;
        var reel=new RenderTexture[20];
        IEnumerator Reel(string label,float seconds,Action<int> each=null) {
            var ages=new float[reel.Length];
            yield return null;
            float start=Now,next=0;int n=0,f=0;
            while(n<reel.Length) {
                float age=Now-start;
                if(age>seconds) break;
                each?.Invoke(f++);
                yield return null;
                if(age<next) continue;
                var view=cam.targetTexture;
                if(!reel[n]) reel[n]=new RenderTexture(view.width,view.height,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
                Graphics.Blit(view,reel[n]);
                ages[n++]=age;next=age+seconds/reel.Length*.85f;
            }
            for(int i=0;i<n;i++) {
                var copy=UnityEngine.Rendering.AsyncGPUReadback.Request(reel[i],0,TextureFormat.RGBA32);copy.WaitForCompletion();
                using var jpg=ImageConversion.EncodeNativeArrayToJPG(copy.GetData<Color32>(),UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm,(uint)reel[i].width,(uint)reel[i].height,0,92);
                System.IO.File.WriteAllBytes($"{prefix}-{label}-{Mathf.RoundToInt(ages[i]*1000):D4}.jpg",jpg.ToArray());
            }
        }
        Pilot foe=null;
        void Face(float far) {
            if(foe==null || !foe.Alive) foe=crew.Find(p=>p.team!=me.team && p.Alive);
            if(foe==null) return;
            foe.shield=0;foe.hp=100;foe.Warp(me.Pos+me.Facing*Vector3.forward*far+Vector3.up*.1f);
        }
        yield return Until(()=>phase==Phase.Countdown && remaining<1.2f,8);
        yield return Reel("count",1.75f);
        forced=new Orders{shoot=true,move=Vector2.up};yield return new WaitForSeconds(2.2f);
        forced=new Orders{};yield return new WaitForSeconds(.3f);
        Face(6);Hurt(foe,me,16);
        yield return Reel("hit",.5f,f=>{if(f is 7 or 14) {Face(6);Hurt(foe,me,16);}});
        yield return new WaitForSeconds(.8f);
        Face(6);Hurt(foe,me,200);yield return Reel("kill",.8f);
        yield return new WaitForSeconds(1);
        invulnerable=false;me.hp=100;me.shield=0;Face(7);
        Hurt(me,foe,30);yield return Reel("hurt",.7f);
        me.hp=62;Hurt(me,foe,34);yield return Reel("hurt2",.7f);
        me.shield=0;Hurt(me,foe,300);yield return Reel("death",1.1f);
        yield return Until(()=>me.Alive,9);yield return Reel("respawn",.8f);
        invulnerable=true;
        forced=new Orders{shoot=true};me.tank=9;yield return Reel("dry",.9f);
        forced=new Orders{};
        for(int i=0;i<9;i++) if(Physics.Raycast(me.Pos+new Vector3(i%3-1,2,i/3-1),Vector3.down,out var floor,6,1)) field.Splat(floor,me.team,1.8f);
        forced=new Orders{dive=true};yield return new WaitForSeconds(.6f);
        me.tank=95;yield return Reel("full",.8f);
        forced=new Orders{};me.meter=.97f;yield return new WaitForSeconds(.5f);
        me.meter=1;yield return Reel("ready",1.2f);
        forced=new Orders{special=true};yield return null;forced=new Orders{};yield return Reel("used",.9f);
        yield return new WaitForSeconds(.8f);
        me.meter=.45f;yield return new WaitForSeconds(.4f);
        forced=new Orders{special=true};yield return null;forced=new Orders{};yield return Reel("refuse",.5f);
        me.tank=14;forced=new Orders{sub=true};yield return null;forced=new Orders{};yield return Reel("noseed",.5f);
        void Flood(int team,float size) {
            foreach(var g in field.faces) for(float u=.1f;u<.95f;u+=.2f) for(float v=.1f;v<.95f;v+=.25f) field.Splat(g,g.Point(g.w*u,g.h*v),team,size);
        }
        Flood(3-me.team,2.1f);yield return new WaitForSeconds(1);
        Flood(me.team,3.2f);yield return Reel("lead",.7f);
        remaining=3.15f;yield return Reel("last",3.1f);
        yield return Until(()=>phase==Phase.End,4);yield return Reel("timeup",.8f);
        yield return Until(()=>phase==Phase.Score,8);yield return Reel("score",3.4f);
        forced=null;
    }

    [Serializable] sealed class Actor {public float x,y,z,yaw,pitch,mx,mz;public int kit,look,team;public bool shoot,dive,cheer;}
    [Serializable] sealed class Blob {public float x,y,z,dx,dy,dz,size;public int team;}
    [Serializable] sealed class Still {
        public string name;public int map,island,width,height,palette;
        public float ex,ey,ez,ax,ay,az,lens,roll,settle,bx,by,bz,bturn;
        public Actor[] cast;public Blob[] ink;
    }
    [Serializable] sealed class Stills {public Still[] takes;}
    IEnumerator Staging(FrameGrab grab,string prefix) {
        var list=JsonUtility.FromJson<Stills>(System.IO.File.ReadAllText(RunCheck.Arg("-jdStage")));
        string only=RunCheck.Arg("-jdOnly");
        foreach(var take in list.takes) {
            if(only!=null && Array.IndexOf(only.Split(','),take.name)<0) continue;
            grab.Setup(cam,take.width,take.height);
            foreach(var canvas in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) canvas.enabled=false;
            var lead=take.cast[0];
            accent=prefs.palette=take.palette;field.Colors(Tint(1),Tint(2));
            prefs.look=lead.look;prefs.kit=lead.kit;
            bool sea=take.island>=0;
            if(sea) {chosen=take.island;Embark();} else {mapIndex=take.map;StartPractice();}
            yield return null;
            yield return new WaitUntil(()=>me!=null && !curtain.Busy && phase==Phase.Live);
            infinite=true;
            var actors=new System.Collections.Generic.List<Pilot>{me};
            if(!sea) {
                for(int i=1;i<crew.Count;i++) Destroy(crew[i].root.gameObject);
                crew.RemoveRange(1,crew.Count-1);
            } else foreach(var w in sentries) w.p.root.gameObject.SetActive(false);
            for(int i=1;i<take.cast.Length;i++) {
                var a=take.cast[i];
                var p=new Pilot(i,a.team,court.root.transform,ColorOf(a.team),cfg,a.look){kit=a.kit};
                actors.Add(p);if(!sea) crew.Add(p);
            }
            // Heights are measured from the ground under each figure; the camera's from the ground under the lead.
            float Ground(float x,float z)=>Physics.Raycast(new Vector3(x,14,z),Vector3.down,out var floor,30,1)?floor.point.y:0;
            float ground=Ground(lead.x,lead.z);
            take.ey+=ground;take.ay+=ground;take.by+=ground;
            foreach(var a in take.cast) a.y+=Ground(a.x,a.z);
            if(sea) foreach(var s in sites) foreach(var prop in new[]{s.kind is SiteType.Star or SiteType.Health?s.art:null,s.ring,s.tick}) if(prop) prop.gameObject.SetActive(false);
            for(int i=0;i<actors.Count;i++) actors[i].Warp(new Vector3(take.cast[i].x,take.cast[i].y,take.cast[i].z));
            foreach(var b in take.ink) if(Physics.Raycast(new Vector3(b.x,b.y,b.z),new Vector3(b.dx,b.dy,b.dz),out var hit,40,1)) field.Splat(hit,b.team,b.size);
            Time.captureDeltaTime=1f/60;
            var turn=Quaternion.LookRotation(new Vector3(take.ax-take.ex,take.ay-take.ey,take.az-take.ez))*Quaternion.Euler(0,0,take.roll);
            holdView=(new Vector3(take.ex,take.ey,take.ez),turn,take.lens);
            int steps=Mathf.CeilToInt(take.settle*60);
            for(int f=0;f<steps;f++) {
                forced=new Orders{shoot=lead.shoot,dive=lead.dive,move=new Vector2(lead.mx,lead.mz)};
                yield return null;
                for(int i=0;i<actors.Count;i++) {
                    var p=actors[i];var a=take.cast[i];
                    p.shield=9;p.tank=cfg.capacity;p.hp=100;p.yaw=a.yaw;p.pitch=a.pitch;p.art.celebrate=a.cheer;
                    if(i>0) TickPilot(p,new Orders{shoot=a.shoot,dive=a.dive,move=new Vector2(a.mx,a.mz)},Time.deltaTime);
                    p.shield=0;p.vertical=0;
                    p.root.position=new Vector3(a.x,a.y,a.z);
                    p.root.rotation=p.Facing;
                }
                if(sea) foreach(var w in sentries) w.p.root.position=new Vector3(0,-400,0);
                if(sea && buddy!=null && take.bz!=0) {
                    buddy.root.position=new Vector3(take.bx,take.by,take.bz);
                    buddy.root.rotation=Quaternion.LookRotation(new Vector3(take.ex-take.bx,0,take.ez-take.bz))*Quaternion.Euler(0,take.bturn,0);buddy.yaw=buddy.root.eulerAngles.y;
                }
                Physics.SyncTransforms();
                if(f==steps-1) grab.instant=prefix+"-"+take.name+".png";
            }
            yield return null;
            Time.captureDeltaTime=0;holdView=null;forced=null;infinite=false;
            foreach(var p in actors) if(p!=me && sea) Destroy(p.root.gameObject);
            if(sea) {ReturnToSea();yield return null;} else Leave();
            yield return new WaitForSecondsRealtime(.4f);
            yield return Until(()=>!curtain.Busy,5);
        }
        accent=prefs.palette=0;prefs.look=Outfit.First;prefs.kit=0;
    }
}
