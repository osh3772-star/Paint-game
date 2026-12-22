using System.Collections;
using UnityEngine;

// Strips of consecutive frames at a fixed 30 steps a second: every weapon, a hit, an out, a wound,
// a dive, a swim and a jump. JellyDrift.exe -jdRound <prefix> -jdReview action [-jdOnly name]
public partial class Drift {
    public IEnumerator ActionReview(FrameGrab grab,string prefix) {
        string only=RunCheck.Arg("-jdOnly");
        int body=Mathf.Clamp(int.Parse(RunCheck.Arg("-jdBody","0")),0,Outfit.Bodies-1),look=prefs.look;
        if(body>0)prefs.look=new Outfit(body,0,0,0,0,0,0,0).Code;
        mapIndex=0;StartPractice();
        yield return null;
        yield return new WaitUntil(()=>me!=null && !curtain.Busy && phase==Phase.Live);
        prefs.look=look;
        Time.captureDeltaTime=1f/30;
        forced=new Orders();infinite=true;
        yield return new WaitForSeconds(.4f);
        var spot=new Vector3(4.2f,.1f,-17.5f);
        IEnumerator Place(int kit,float range) {
            field.Clear();me.kit=kit;me.meter=0;me.Warp(spot);me.yaw=0;me.pitch=9;me.charge=0;me.rounds=0;
            for(int i=1;i<crew.Count;i++) {
                var q=crew[i];q.dead=0;q.hp=100;q.root.gameObject.SetActive(true);
                q.Warp(i==1?spot+new Vector3(0,0,range):new Vector3(-12-i,.1f,-15));q.yaw=180;
            }
            var orders=new Orders();
            forced=orders;
            for(int i=0;i<14;i++) yield return null;
        }
        IEnumerator Strip(string id,int count,int stride=1) {
            if(only!=null && only!=id) yield break;
            for(int i=0;i<count;i++) {
                grab.instant=$"{prefix}-{id}-{i:00}.png";
                for(int k=0;k<stride;k++) yield return null;
            }
        }
        IEnumerator Hold(Orders o,int frames) {forced=o;for(int i=0;i<frames;i++) yield return null;}
        for(int kit=0;kit<8;kit++) {
            if(only!=null && only!="kit"+kit) continue;
            yield return Place(kit,kit is 1 or 7?3.4f:7.5f);
            float wind=cfg.kits[kit].wind;
            if(wind>0) {
                yield return Hold(new Orders{shoot=true},Mathf.CeilToInt(wind*30)+3);
                forced=new Orders();
            } else yield return Hold(new Orders{shoot=true,move=kit==1?Vector2.up:default},kit==3?1:9);
            yield return Strip("kit"+kit,9,kit==3?3:1);
        }
        if(only is null or "out") {
            yield return Place(0,6);
            Hurt(crew[1],me,64);yield return null;yield return null;Hurt(crew[1],me,64);
            yield return Strip("out",9,2);
        }
        if(only is null or "wound") {
            yield return Place(0,6);
            me.shield=0;Hurt(me,crew[1],34);
            yield return Strip("wound",9,1);
        }
        if(only is null or "swim") {
            yield return Place(0,16);
            for(float z=0;z<13;z+=1.1f) FloorSplash(me,spot+Vector3.forward*z,1.7f);
            yield return Hold(new Orders{move=Vector2.up},7);
            forced=new Orders{dive=true,move=Vector2.up};
            yield return Strip("swim",9,2);
            forced=new Orders{dive=true,jump=true,jumpHeld=true,move=Vector2.up};yield return null;
            forced=new Orders{dive=true,jumpHeld=true,move=Vector2.up};
            yield return Strip("leap",9,2);
        }
        if(only is null or "run") {
            yield return Place(0,16);
            forced=new Orders{move=Vector2.up};yield return Strip("start",9,2);
            forced=new Orders{move=Vector2.right};yield return Strip("cut",9,2);
            forced=new Orders();yield return Strip("stop",9,2);
        }
        if(only is null or "jump") {
            yield return Place(0,16);
            yield return Hold(new Orders{move=Vector2.up},10);
            forced=new Orders{jump=true,jumpHeld=true,move=Vector2.up};yield return null;
            forced=new Orders{jumpHeld=true,move=Vector2.up};
            yield return Strip("jump",15,2);
        }
        if(only is null or "blast") {
            yield return Place(0,6);
            forced=new Orders{sub=true};me.pitch=2;yield return null;forced=new Orders();
            yield return Strip("blast",12,3);
        }
        Time.captureDeltaTime=0;
        Debug.Log("RESULT ACTION done");
        Application.Quit();
    }
}
