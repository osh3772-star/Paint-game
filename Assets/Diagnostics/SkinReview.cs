using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

// -jdReview 6: one capture of every screen that draws UISkin art, with and without a gamepad attached.
public partial class Drift {
    public IEnumerator SkinReview(FrameGrab grab,string prefix) {
        IEnumerator Shot(string label,float wait=.45f) {
            yield return new WaitForSecondsRealtime(wait);
            grab.Grab(prefix+"-"+label+".png");
            yield return new WaitUntil(()=>!grab.saving);
        }
        IEnumerator Until(System.Func<bool> done,float limit) {
            float end=Time.realtimeSinceStartup+limit;
            while(!done() && Time.realtimeSinceStartup<end) yield return null;
        }
        yield return Shot("title");
        Go(Page.Hub);yield return Shot("hub");
        var pad=InputSystem.AddDevice<Gamepad>();
        yield return Shot("hub-pad");
        Go(Page.Main);yield return Shot("main-pad");
        InputSystem.RemoveDevice(pad);
        Go(Page.Main);focus=2;yield return Shot("main");
        focus=3;yield return Shot("m-focus",.04f);
        Go(Page.Credits);yield return Shot("m-tape",.07f);
        OpenSettings();yield return Shot("settings");
        tab=1;yield return Shot("display");
        tab=2;focus=4;yield return Shot("audio");
        Go(Page.Main);Choose(Page.Kit);yield return Shot("kit");
        Go(Page.Main);Choose(Page.Style);yield return Shot("style");
        Go(Page.Main);Go(Page.Solo);yield return Shot("solo");
        Edit(L("이름","Name"),"Ink",12,_=>{});yield return Shot("keyboard");
        pad=InputSystem.AddDevice<Gamepad>();yield return Shot("keyboard-pad");InputSystem.RemoveDevice(pad);
        Go(Page.Main);Alert(L("방 목록을 불러오지 못했습니다.","Room list unavailable."));yield return Shot("message");
        Go(Page.Credits);yield return Shot("credits");
        Go(Page.Journal);yield return Shot("journal");
        Go(Page.Chart);yield return Shot("chart");
        chosen=2;yield return Shot("chart-locked");chosen=0;
        Go(Page.Workshop);yield return Shot("workshop");
        Go(Page.Brief);yield return Shot("brief");
        Go(Page.HowTo);yield return Shot("guide");
        Go(Page.Main);
        curtain.hold=true;curtain.Go(()=>{});yield return Shot("loading",.4f);curtain.hold=false;
        yield return Until(()=>!curtain.Busy,3);

        StartPractice();yield return Until(()=>!curtain.Busy && phase==Phase.Live,8);
        me.meter=.58f;me.tank=cfg.capacity*.62f;
        yield return Shot("practice");
        me.tank=0;yield return Shot("low-ink",.1f);
        Go(Page.Pause);yield return Shot("pause");
        Go(Page.None);

        practice=soloTest=false;LocalGame();
        invulnerable=true;
        yield return Shot("lineup",.3f);
        yield return Until(()=>phase==Phase.Live,8);
        forced=new Orders{shoot=true,move=Vector2.up};
        yield return new WaitForSeconds(4);
        me.meter=.4f;yield return Shot("match");
        me.meter=1;yield return Shot("ready");
        forced=new Orders{chart=true};opened=true;
        yield return Shot("map");
        opened=false;forced=null;
        remaining=.05f;yield return Shot("time-up",.3f);
        yield return Until(()=>phase==Phase.Score,8);
        yield return Shot("m-results",.32f);
        yield return Shot("results",1.1f);

        Leave();yield return Until(()=>Shown==Page.Main,4);
        chosen=0;Go(Page.Chart);StartVoyage();
        yield return Until(()=>!curtain.Busy && AtSea,10);
        yield return Shot("voyage-intro",.2f);
        yield return Until(()=>phase==Phase.Live,10);
        me.meter=.7f;yield return Shot("voyage");
        forced=new Orders{chart=true};opened=true;
        yield return Shot("voyage-map");
        opened=false;forced=null;
        collected=3;tookVault=true;EndVoyage(true);
        yield return Shot("voyage-end",.25f);
        yield return Until(()=>phase==Phase.Score,8);
        yield return Shot("m-emblem",.4f);
        yield return Shot("voyage-score",.6f);
        Go(Page.Journal);yield return Shot("journal-after");
        Debug.Log("RESULT SKIN shots done");
        Application.Quit(0);
    }
    // -jdReview 7: only the match result, mid-animation and settled, for quick design passes.
    public IEnumerator SkinQuick(FrameGrab grab,string prefix) {
        IEnumerator Shot(string label,float wait) {
            yield return new WaitForSecondsRealtime(wait);
            grab.Grab(prefix+"-"+label+".png");
            yield return new WaitUntil(()=>!grab.saving);
        }
        float end=Time.realtimeSinceStartup+12;
        practice=soloTest=false;LocalGame();
        while(phase!=Phase.Live && Time.realtimeSinceStartup<end) yield return null;
        forced=new Orders{shoot=true,move=Vector2.up};
        yield return new WaitForSeconds(3);
        forced=null;
        // -jdOutcome win|lose paints a share of every face for one side so both verdicts can be reviewed.
        string outcome=RunCheck.Arg("-jdOutcome");
        if(outcome!=null) {
            int side=outcome=="lose"?3-me.team:me.team;
            foreach(var f in field.faces) for(float u=.1f;u<.9f;u+=.2f) for(float v=.1f;v<.9f;v+=.25f) field.Splat(f,f.Point(f.w*u,f.h*v),side,2.4f);
            yield return null;
        }
        remaining=.05f;
        end=Time.realtimeSinceStartup+10;
        while(phase!=Phase.Score && Time.realtimeSinceStartup<end) yield return null;
        yield return Shot("q-results-early",.45f);
        yield return Shot("q-results",1.2f);
        Debug.Log("RESULT SKIN quick done");
        Application.Quit(0);
    }
}
