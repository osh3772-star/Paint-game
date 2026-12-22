using System.Collections;
using UnityEngine;

// Fixed views of the four arenas with the same painted patches, for before and after pictures.
// JellyDrift.exe -jdRound <prefix> -jdReview look [-jdQuality 0|1] [-jdInk 0..4]
public partial class Drift {
    public IEnumerator LookReview(FrameGrab grab,string prefix) {
        int previous=mapIndex;
        for(int map=0;map<4;map++) {
            mapIndex=map;
            accent=prefs.palette=int.Parse(RunCheck.Arg("-jdInk","0"));field.Colors(Tint(1),Tint(2));
            StartPractice();
            yield return null;
            yield return new WaitUntil(()=>me!=null && !curtain.Busy && phase==Phase.Live && court.arena==map);
            forced=new Orders();
            yield return new WaitForSeconds(.4f);
            PaintSample();
            foreach(var canvas in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) canvas.enabled=false;
            // Shade: stand in the lee of the centre block, then on open floor.
            (string id,Vector3 eye,Vector3 aim,float lens)[] views={
                ("wide",new(14.6f,6.4f,-20.5f),new(-2,.4f,2),58),
                ("low",new(-6.2f,1.15f,-14.8f),new(2.4f,.35f,-6),55),
                ("ink",new(3.1f,2.1f,-17.6f),new(4.9f,0,-14.4f),42),
                ("sea",new(-19.5f,3.4f,-12),new(-34,-2.4f,14),60)};
            me.Warp(new Vector3(4.2f,.3f,-13.6f));
            foreach(var view in views) {
                holdView=(view.eye,Quaternion.LookRotation(view.aim-view.eye),view.lens);
                yield return new WaitForSeconds(.12f);
                grab.Grab($"{prefix}-m{map}-{view.id}.png",3);
                yield return new WaitUntil(()=>!grab.saving);
            }
            holdView=null;forced=null;
            Leave();
            yield return new WaitForSeconds(.3f);
            yield return new WaitUntil(()=>!curtain.Busy);
        }
        mapIndex=previous;
        Debug.Log("RESULT LOOK views=16");
        Application.Quit();
    }
    void PaintSample() {
        // A repeatable scatter: two lanes that meet, and one box wall.
        var state=Random.state;Random.InitState(4177);
        for(int i=0;i<150;i++) {
            int team=i%3==0?2:1;
            float x=team==1?Random.Range(1.2f,7.4f):Random.Range(-7.4f,-.2f),z=Random.Range(-19.5f,-6.5f);
            if(Physics.Raycast(new Vector3(x,9,z),Vector3.down,out var hit,12)) field.Splat(hit,team,Random.Range(.45f,1.25f));
        }
        for(int i=0;i<16;i++) {
            var from=new Vector3(Random.Range(-3.4f,3.4f),Random.Range(.3f,1.5f),-19.8f);
            if(Physics.Raycast(from,Vector3.forward,out var hit,14)) field.Splat(hit,1,Random.Range(.3f,.7f));
        }
        Random.state=state;
    }
}
