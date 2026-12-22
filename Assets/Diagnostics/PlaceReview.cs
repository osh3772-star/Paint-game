using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Player-height views of every place, and a moving strip for shimmer.
// JellyDrift.exe -batchmode -jdPlace <prefix> [-jdQuality 0|1] [-jdOnly m0,i3,run0,runi0,read0] [-jdBench 1] [-jdTint 0-4]
public partial class Drift {
    public IEnumerator PlaceReview(FrameGrab grab,string prefix,string only) {
        var picks=only==null?null:new HashSet<string>(only.Split(','));
        bool bench=RunCheck.Arg("-jdBench")!=null;
        var costs=new List<float>();
        bool Wanted(string id)=>picks==null || picks.Contains(id);
        void Bare() {foreach(var canvas in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) canvas.enabled=false;}
        IEnumerator Shot(string id,Vector3 eye,Vector3 aim,float lens=63) {
            holdView=(eye,Quaternion.LookRotation(aim-eye),lens);
            yield return new WaitForSeconds(.1f);
            if(bench) {yield return null;Bench(id);yield break;}
            grab.Grab($"{prefix}-{id}.png",3);
            yield return new WaitUntil(()=>!grab.saving);
        }
        int shots=0;
        // The longest frame while a place is built.
        IEnumerator Built(string id,System.Func<bool> ready) {
            float worst=0;
            do {yield return null;worst=Mathf.Max(worst,Time.unscaledDeltaTime);} while(!ready());
            Debug.Log($"RESULT LOAD {id} {worst*1000:F0} ms");
        }
        prefs.palette=accent=Mathf.Clamp(int.Parse(RunCheck.Arg("-jdTint","0")),0,4);UpdateRules();
        // The same view bare, with three rivals in front of the walls, and painted: how well each stands out.
        IEnumerator Readable(string at,float roof) {
            (Vector3 eye,Vector3 aim)[] looks={
                (new(.4f,roof+2.05f,-.6f),new(3,1.1f,14)),(new(.4f,roof+2.05f,.3f),new(-16,.9f,-3)),
                (new(-16.8f,2.1f,-25.6f),new(-1,.9f,-3)),(new(16.8f,2.1f,25.6f),new(1,.9f,3)),
                (new(.6f,2.3f,-26.6f),new(0,1.1f,-6))};
            var rivals=crew.FindAll(p=>p!=me);
            void Seen(Pilot p,bool on) {foreach(var r in p.root.GetComponentsInChildren<Renderer>(true)) r.enabled=on;}
            IEnumerator Still(string id) {
                yield return null;yield return null;
                grab.Grab($"{prefix}-{at}{id}.png",3);
                yield return new WaitUntil(()=>!grab.saving);
            }
            Seen(me,false);Time.timeScale=0;
            for(int step=0;step<2;step++) {
                if(step==1) PlacePaint(18,27,1);
                for(int v=0;v<looks.Length;v++) {
                    var (eye,aim)=looks[v];
                    holdView=(eye,Quaternion.LookRotation(aim-eye),63);
                    if(step==1) {yield return Still(v+"c");continue;}
                    foreach(var p in crew) p.body.enabled=false;
                    var spots=new Vector3[rivals.Count];
                    var ahead=new Vector3(aim.x-eye.x,0,aim.z-eye.z).normalized;
                    for(int i=0;i<spots.Length;i++) {
                        var way=Quaternion.Euler(0,(i-1)*15,0)*ahead;
                        float far=Physics.Raycast(new Vector3(eye.x,1,eye.z)+way*4,way,out var wall,16)?wall.distance+3.1f:15;
                        var spot=new Vector3(eye.x,7,eye.z)+way*far;
                        spot.y=Physics.Raycast(spot,Vector3.down,out var ground,9)?ground.point.y+.03f:.03f;
                        spots[i]=spot;
                    }
                    for(int i=0;i<spots.Length;i++) {
                        rivals[i].Warp(spots[i]);
                        rivals[i].yaw=Quaternion.LookRotation(-ahead).eulerAngles.y+(i-1)*35;
                        for(int k=0;k<40;k++) rivals[i].Show(.05f);
                        Seen(rivals[i],false);
                    }
                    yield return Still(v+"a");
                    foreach(var p in rivals) Seen(p,true);
                    yield return Still(v+"b");
                    foreach(var p in rivals) Seen(p,false);
                }
            }
            Time.timeScale=1;
        }
        // Whole frames of one view, finished on the GPU each time. The best block is the least disturbed.
        void Bench(string id) {
            float best=1e9f;
            for(int block=0;block<8;block++) {
                var clock=System.Diagnostics.Stopwatch.StartNew();
                for(int i=0;i<12;i++) {
                    cam.Render();
                    UnityEngine.Rendering.AsyncGPUReadback.Request(cam.targetTexture,0,900,1,450,1,0,1).WaitForCompletion();
                }
                best=Mathf.Min(best,(float)clock.Elapsed.TotalMilliseconds/12);
            }
            costs.Add(best);Debug.Log($"RESULT BENCH {id} {best:F2}");
        }
        for(int map=0;map<4;map++) {
            bool still=Wanted("m"+map),run=Wanted("run"+map),read=picks!=null && Wanted("read"+map);
            if(!still && !run && !read) continue;
            mapIndex=map;StartPractice();
            yield return null;
            yield return Built("m"+map,()=>me!=null && !curtain.Busy && phase==Phase.Live && court.arena==map);
            forced=new Orders();
            yield return new WaitForSeconds(.4f);
            string at="m"+map+"-";
            float roof=map==0?1.7f:map==3?1.35f:0;
            Bare();
            if(read) yield return Readable("r"+map+"-",roof);
            else PlacePaint(18,27,1);
            if(still) {
                yield return Shot(at+"1spawn",new(.6f,2.3f,-26.6f),new(0,1.1f,-6));
                yield return Shot(at+"2mid",new(.4f,roof+2.05f,-.6f),new(3,1.1f,14));
                yield return Shot(at+"3west",new(.4f,roof+2.05f,.3f),new(-16,.9f,-3));
                yield return Shot(at+"4sw",new(-16.8f,2.1f,-25.6f),new(-1,.9f,-3));
                yield return Shot(at+"5se",new(16.8f,2.1f,-25.6f),new(1,.9f,-3));
                yield return Shot(at+"6nw",new(-16.8f,2.1f,25.6f),new(-1,.9f,3));
                yield return Shot(at+"7ne",new(16.8f,2.1f,25.6f),new(1,.9f,3));
                yield return Shot(at+"8side",new(13,2.2f,-1.5f),new(28,1.9f,7));
                yield return Shot(at+"9end",new(-2.5f,2.2f,18.5f),new(3,3.2f,40));
                shots+=9;
            }
            if(run) {
                Time.captureFramerate=60;
                for(int k=0;k<12;k++) {
                    var eye=new Vector3(9.2f+k*.02f,2.1f,-25+k*.105f);
                    holdView=(eye,Quaternion.LookRotation(new Vector3(-9+k*.05f,-1.4f,34)),63);
                    yield return new WaitForEndOfFrame();
                    grab.instant=$"{prefix}-run{map}-{k:D2}.png";
                    yield return null;yield return null;
                }
                Time.captureFramerate=0;
            }
            holdView=null;forced=null;Leave();
            yield return new WaitForSeconds(.3f);
            yield return new WaitUntil(()=>!curtain.Busy);
        }
        invulnerable=true;
        for(int i=0;i<Logbook.Count;i++) {
            bool still=Wanted("i"+i),run=Wanted("runi"+i);
            if(!still && !run) continue;
            chosen=i;Embark();
            yield return Built("i"+i,()=>phase==Phase.Live);
            forced=new Orders();
            PlacePaint(18,27,2);
            yield return new WaitForSeconds(.3f);
            Bare();
            string at="i"+i+"-";
            var p=court.island.piers;
            var last=p[^1].at;var side=p[2].at;var far=p[p.Count/2+1].at;
            if(run) {
                Time.captureFramerate=60;
                for(int k=0;k<12;k++) {
                    var eye=new Vector3(2.4f+k*.02f,2.3f,-25+k*.105f);
                    holdView=(eye,Quaternion.LookRotation(new Vector3(-7+k*.05f,-1.2f,34)),63);
                    yield return new WaitForEndOfFrame();
                    grab.instant=$"{prefix}-runi{i}-{k:D2}.png";
                    yield return null;yield return null;
                }
                Time.captureFramerate=0;
            }
            if(!still) {holdView=null;forced=null;continue;}
            yield return Shot(at+"1home",new(.6f,2.3f,-25.7f),new(0,.9f,-6));
            yield return Shot(at+"2over",new(17,8.5f,-31),new(-1,0,2),58);
            yield return Shot(at+"3east",side+new Vector3(-2.6f,2.1f,-2),new(26,2.6f,side.z+13));
            yield return Shot(at+"4west",side+new Vector3(0,2.1f,2),new(-26,1.4f,side.z+9));
            yield return Shot(at+"5back",last+new Vector3(1.5f,2.3f,3),new(-3,.6f,-10));
            yield return Shot(at+"6far",far+new Vector3(.5f,2.1f,-2),new(8,3.4f,46));
            shots+=6;holdView=null;forced=null;
        }
        if(bench) {float sum=0;foreach(float c in costs) sum+=c;Debug.Log($"RESULT BENCH mean {sum/costs.Count:F2}");}
        Debug.Log("RESULT PLACE views="+shots);
        Application.Quit();
    }
    void PlacePaint(float wide,float deep,int home) {
        var state=Random.state;Random.InitState(9041);
        for(int i=0;i<620;i++) {
            float x=Random.Range(-wide,wide),z=Random.Range(-deep,deep);
            if(Mathf.PerlinNoise(x*.17f+7,z*.17f+3)<.44f) continue;
            int team=z+Random.Range(-5f,5f)<0?1:2;if(home==2) team=Random.value<.75f?1:2;
            if(Physics.Raycast(new Vector3(x,9,z),Vector3.down,out var hit,12)) field.Splat(hit,team,Random.Range(.5f,1.35f));
        }
        for(int i=0;i<120;i++) {
            var from=new Vector3(Random.Range(-wide,wide),Random.Range(.4f,1.7f),Random.Range(-deep,deep));
            var way=Quaternion.Euler(0,90*(i%4),0)*Vector3.forward;
            if(Physics.Raycast(from,way,out var hit,6)) field.Splat(hit,from.z<0?1:2,Random.Range(.3f,.8f));
        }
        Random.state=state;
    }
}
public sealed class PlaceCheck : MonoBehaviour {
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch() {if(RunCheck.Arg("-jdPlace")!=null) new GameObject("Place check").AddComponent<PlaceCheck>();}
    IEnumerator Start() {
        yield return null;
        var grab=gameObject.AddComponent<FrameGrab>();
        grab.Setup(Camera.main,1920,1080);
        yield return FindFirstObjectByType<Drift>().PlaceReview(grab,RunCheck.Arg("-jdPlace"),RunCheck.Arg("-jdOnly"));
    }
}
