using UnityEngine;
using System.Collections;
public partial class Drift {
    public IEnumerator ScreenReview(FrameGrab grab,string prefix) {
        IEnumerator Shot(string name) {
            yield return new WaitForSeconds(.4f);
            grab.Grab(prefix+"-"+name+".png");
            yield return new WaitUntil(()=>!grab.saving);
        }
        yield return Shot("title");
        Go(Page.Hub);yield return Shot("hub");focus=1;yield return Shot("explore");
        Go(Page.Main);yield return Shot("home");
        Choose(Page.Style);yield return Shot("style");
        int originalLook=prefs.look;
        focus=1;
        var paletteSample=new Outfit(0,1,4,1,0,0,0,0);
        angle=24;
        foreach(int shade in new[]{0,1,4,8}) {
            prefs.look=paletteSample.Cycle(11,shade);
            yield return Shot("tone"+shade);
        }
        prefs.look=originalLook;focus=0;
        Outfit[] looks={
            new(0,0,0,0,0,0,0,0),new(1,0,0,0,0,0,0,0),new(2,0,0,0,0,0,0,0),
            new(0,1,1,0,0,0,0,0),new(2,2,2,0,0,0,0,0),new(0,3,3,0,0,0,0,0),
            new(2,4,4,0,0,0,1,0),new(0,0,0,1,0,1,0,0),new(2,0,0,0,1,2,0,1),
            new(1,2,3,2,2,0,1,1),new(0,4,1,1,2,1,1,0),new(1,4,4,0,0,0,0,0)};
        for(int n=0;n<looks.Length;n++) {
            prefs.look=looks[n].Code;
            prefs.kit=n<3?0:n%8;
            angle=24;yield return Shot("crew"+n.ToString("D2"));
            angle=185;yield return Shot("back"+n.ToString("D2"));
        }
        prefs.kit=0;
        prefs.look=originalLook;angle=0;
        Go(Page.Main);Choose(Page.Kit);yield return Shot("kit");
        for(int w=0;w<11;w++) {
            prefs.kit=w<8?w:w==8?0:w==9?5:7;
            prefs.look=new Outfit(0,0,0,0,0,0,0,w>=8?7:0,w%5+1).Code;
            angle=-15;yield return Shot("weapon"+w.ToString("D2"));
        }
        prefs.kit=0;
        prefs.look=10;angle=37;yield return Shot("look2");
        prefs.look=21;angle=194;yield return Shot("look3");
        prefs.look=27;angle=0;prefs.kit=1;yield return Shot("wheel");
        prefs.look=0;prefs.kit=0;Go(Page.Main);Go(Page.Solo);yield return Shot("solo");
        Go(Page.Main);OpenSettings();yield return Shot("settings");
        Go(Page.Main);
        prefs.look=looks[6].Cycle(11,6);StartPractice();yield return new WaitForSeconds(.55f);yield return Shot("practice");
        forced=new Orders{sub=true};yield return Shot("toss");
        forced=new Orders{dive=true};
        yield return Shot("dive");
        // Exercise the same paint read and input path as a player. Assert the mesh
        // that is actually visible, so an empty dive transform cannot regress silently.
        if(Physics.Raycast(me.Pos+Vector3.up*.27f,Vector3.down,out var ground,.61f,1)) {
            field.Splat(ground,me.team,5.8f);
            yield return Shot("ink-still");
            bool VisibleSquid()=>me.form==Form.Flow && me.drop.gameObject.activeInHierarchy &&
                !me.walker.gameObject.activeInHierarchy && me.drop.GetComponentInChildren<SkinnedMeshRenderer>()!=null;
            bool still=VisibleSquid() && me.Hidden;
            forced=new Orders{dive=true,move=Vector2.up*.48f};
            yield return Shot("ink-swim");
            bool swim=VisibleSquid() && !me.Hidden;
            forced=new Orders();
            yield return Shot("emerge");
            bool back=!me.Diving && !me.drop.gameObject.activeInHierarchy && me.walker.gameObject.activeInHierarchy;
            Debug.Log($"VERIFY swim still={still} moving={swim} emerged={back}");
            if(!still || !swim || !back) {Application.Quit(7);yield break;}
        } else {Debug.LogError("Missing ink probe surface");Application.Quit(7);yield break;}
        forced=null;
        practice=soloTest=false;LocalGame();
        yield return Shot("intro");
        yield return new WaitForSeconds(3.3f);
        forced=new Orders{shoot=true,move=Vector2.up};
        yield return Shot("match");
        forced=new Orders{chart=true};opened=true;
        yield return Shot("map");opened=false;
        mapIndex=1;forced=new Orders{shoot=true};
        yield return Shot("night");
        forced=new Orders{shoot=true,special=true};me.meter=1;
        yield return Shot("shower");
        forced=new Orders{move=Vector2.up,shoot=true};
        yield return new WaitForSeconds(7.8f);yield return Shot("race");
        remaining=.05f;yield return Shot("time");yield return new WaitForSeconds(1.33f);
        yield return Shot("end");
        Application.Quit();
    }
}
