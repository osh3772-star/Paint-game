using System.Collections;
using UnityEngine;

// Every ultimate, thrown skill and weapon perk against dummies: strips of frames, painted cells and damage dealt.
// JellyDrift.exe -jdRound <prefix> -jdReview ults [-jdOnly ult3|sea] [-jdBody 3] [-jdSide 1]
public partial class Drift {
    // The same ultimates among the guards of an island.
    IEnumerator SeaReview(FrameGrab grab,string prefix) {
        int kept=prefs.kit;
        for(int u=0;u<cfg.ults.Length;u++) {
            prefs.kit=System.Array.FindIndex(cfg.kits,k=>k.ult==u);
            chosen=int.Parse(RunCheck.Arg("-jdMap","0"));Embark();
            yield return null;
            yield return new WaitUntil(()=>me!=null && !curtain.Busy && phase==Phase.Live);
            Time.captureDeltaTime=1f/30;forced=new Orders();
            for(int i=0;i<12;i++) yield return null;
            float before=0,after=0;int down=0,met=Mathf.Min(3,sentries.Count);
            for(int i=0;i<met;i++) {
                var q=sentries[i].p;q.Warp(me.Pos+me.Facing*new Vector3((i-1)*1.4f,.2f,6+i));before+=q.hp;
            }
            me.meter=1;me.shield=5;
            for(int i=0;i<110;i++) {
                forced=new Orders{special=i==0,shoot=i>6 && (u==7 || u==2),move=u==6?Vector2.up:Vector2.zero};
                if(i==34) grab.instant=$"{prefix}-sea{u}.png";
                yield return null;
            }
            for(int i=0;i<met;i++) {var q=sentries[i].p;if(q.Alive) after+=q.hp;else down++;}
            Debug.Log($"RESULT sea{u} kit={me.kit} guards={met} damage={before-after:F0} down={down} phase={phase}");
            Time.captureDeltaTime=0;
        }
        prefs.kit=kept;forced=null;
        Debug.Log("RESULT ULTS done");Application.Quit();
    }
    public IEnumerator UltReview(FrameGrab grab,string prefix) {
        string only=RunCheck.Arg("-jdOnly");
        string aside=RunCheck.Arg("-jdSide");
        if(only=="sea") {yield return SeaReview(grab,prefix);yield break;}
        int body=Mathf.Clamp(int.Parse(RunCheck.Arg("-jdBody","0")),0,Outfit.Bodies-1),look=prefs.look;
        if(body>0) prefs.look=new Outfit(body,0,0,0,0,0,0,0).Code;
        mapIndex=int.Parse(RunCheck.Arg("-jdMap","0"));StartPractice();
        yield return null;
        yield return new WaitUntil(()=>me!=null && !curtain.Busy && phase==Phase.Live);
        prefs.look=look;
        Time.captureDeltaTime=1f/30;
        forced=new Orders();infinite=true;
        yield return new WaitForSeconds(.4f);
        var spot=new Vector3(4.2f,.1f,-17.5f);
        float dealt=0;int outs=0,cells=0;
        var health=new float[crew.Count];var fallen=new int[crew.Count];
        IEnumerator Place(int kit,float range,bool second=false,float pitch=7) {
            field.Clear();ClearFeats();blooms.Clear();
            me.kit=kit;me.ApplyWeaponStyle(new Outfit(body,0,0,0,0,0,0,second?3:0).Code);
            me.dead=0;me.root.gameObject.SetActive(true);me.shield=0;
            me.Warp(spot);me.yaw=0;me.pitch=pitch;me.meter=0;me.charge=0;me.rounds=0;me.castLeft=0;me.subtime=0;me.cooldown=0;me.hp=100;me.tank=100;
            for(int i=1;i<crew.Count;i++) {
                var q=crew[i];q.dead=0;q.hp=100;q.shield=0;q.root.gameObject.SetActive(true);
                q.Warp(i==1?spot+new Vector3(0,0,range):i==2?spot+new Vector3(-1.9f,0,range+1.6f):i==3?spot+new Vector3(1.7f,0,range+2.9f):new Vector3(-12-i,.1f,-15));q.yaw=180;
                health[i]=100;fallen[i]=q.downs;
            }
            dealt=0;outs=0;forced=new Orders();
            for(int i=0;i<14;i++) yield return null;
            cells=field.count[me.team];
        }
        void Tally() {
            for(int i=1;i<crew.Count;i++) {
                var q=crew[i];if(q.team==me.team) continue;
                if(q.downs>fallen[i]) {outs+=q.downs-fallen[i];dealt+=health[i];fallen[i]=q.downs;health[i]=0;}
                if(q.hp<health[i]) dealt+=health[i]-q.hp;
                health[i]=q.hp;
            }
            if(aside=="2") {
                var near=me.Pos+new Vector3(-1.9f,1.5f,3.1f);
                holdView=(near,Quaternion.LookRotation(me.Pos+Vector3.up*.95f-near),44);
            } else if(aside!=null) {
                var eye=me.Pos+new Vector3(9.5f,4.3f,1.5f);
                holdView=(eye,Quaternion.LookRotation(me.Pos+new Vector3(0,.9f,5.5f)-eye),62);
            }
        }
        IEnumerator Run(string id,int frames,int stride,System.Func<int,Orders> play) {
            int shots=0;
            for(int i=0;i<frames;i++) {
                forced=play(i);
                if(i%stride==0) grab.instant=$"{prefix}-{id}-{shots++:00}.png";
                yield return null;Tally();
            }
            forced=new Orders();
            for(int i=0;i<45;i++) {yield return null;Tally();}
            holdView=null;
            Debug.Log($"RESULT {id} painted={field.count[me.team]-cells} damage={dealt:F0} outs={outs} guard={me.guard:F2} hp={me.hp:F0}");
        }
        bool Wanted(string id)=>only==null || only==id;
        for(int u=0;u<cfg.ults.Length;u++) {
            if(!Wanted("ult"+u)) continue;
            int kit=System.Array.FindIndex(cfg.kits,k=>k.ult==u);
            yield return Place(kit,u is 6 or 7 or 1?6:u==4?5:9);
            me.meter=1;
            var skill=cfg.ults[u];
            int frames=Mathf.CeilToInt(30*Mathf.Min(6,u switch {0=>skill.wind+skill.hold+.5f,1=>skill.wind+skill.reach/skill.speed+.3f,2=>skill.wind+skill.time+.3f,
                3=>skill.wind+skill.hold+.5f,4=>4,5=>skill.wind+skill.time+1.2f,6=>skill.wind+skill.time+.4f,_=>2.6f}));
            int captured=u;
            yield return Run("ult"+u,frames,Mathf.Max(1,frames/18),i=>new Orders{special=i==0,
                move=captured==6?new Vector2(0,1):captured==2?new Vector2(.4f,0):default,shoot=captured==7,
                look=captured==2?new Vector2(12*Mathf.Sin(i*.09f)*.033f*4,0):captured==6?new Vector2(i>40?2.2f:0,0):default});
        }
        for(int s=0;s<cfg.subs.Length;s++) {
            if(!Wanted("sub"+s)) continue;
            int kit=System.Array.FindIndex(cfg.kits,k=>k.sub==s);
            yield return Place(kit,s==3?5.5f:7.5f,false,s==2?4:2);
            var skill=cfg.subs[s];
            int frames=s switch {0=>40,1=>64,2=>64,3=>120,_=>110};
            int captured=s;
            yield return Run("sub"+s,frames,Mathf.Max(1,frames/18),i=>{
                if(captured==3 && i==52) crew[1].Warp(me.Pos+me.Facing*Vector3.forward*4.4f);
                return new Orders{sub=i==0};});
        }
        for(int k=0;k<8;k++) {
            if(!Wanted("perk"+k)) continue;
            yield return Place(k,k is 1 or 7?4.2f:k==6?6.5f:7.5f,k is 5 or 7);
            int captured=k;
            if(k==5) {me.yaw=0;crew[1].yaw=180;}
            yield return Run("perk"+k,k==1?72:k==3?60:k==5?70:k==7?60:k==6?54:66,4,i=>captured switch {
                1=>new Orders{shoot=true,move=Vector2.up},
                2 or 4=>new Orders{shoot=i<44},
                3=>new Orders{shoot=i<2},
                5=>Guarding(i),
                6=>new Orders{shoot=true,move=new Vector2(i<20?1:-1,0),jump=i is 10 or 26},
                7=>new Orders{shoot=true,move=Vector2.up*.4f},
                _=>new Orders{shoot=true}});
        }
        if(Wanted("bow")) {
            yield return Place(5,8);
            yield return Run("bow",80,4,i=>new Orders{shoot=i%40<30});
        }
        if(Wanted("slam")) {
            yield return Place(7,4);
            yield return Run("slam",60,4,i=>new Orders{shoot=true});
        }
        Time.captureDeltaTime=0;
        Debug.Log("RESULT ULTS done");
        Application.Quit();
        Orders Guarding(int i) {
            if(i>14 && i%6==0) Hurt(me,crew[1],24);
            return new Orders{shoot=true};
        }
    }
}
