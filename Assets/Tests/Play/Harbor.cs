using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using System.Collections;
using UnityEngine.SceneManagement;
using System.Linq;
using System;
// SceneManager.sceneLoaded runs after OnEnable and before Start/Boot. Only
// the Drift in a Harbor scene opened by this fixture gets an in-memory profile.
// Keep the flag on that instance after teardown: a final Update can still run.
public abstract class IsolatedHarborFixture {
    [SetUp] public void IsolateLoadedHarbor() { SceneManager.sceneLoaded+=UseFixtureProfile; }
    [TearDown] public void FinishHarborFixture() { SceneManager.sceneLoaded-=UseFixtureProfile; }
    static void UseFixtureProfile(Scene scene,LoadSceneMode mode) {
        if(scene.name!="Harbor") return;
        int found=0;
        foreach(var root in scene.GetRootGameObjects()) {
            foreach(var g in root.GetComponentsInChildren<MonoBehaviour>(true)) {
                if(!g || g.GetType().FullName!="Drift") continue;
                // Fail closed if the test seam moves; never run Boot against the player profile.
                try {
                    var flag=g.GetType().GetField("fixtureProfile",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
                    Assert.NotNull(flag,"Missing fixture profile guard");
                    flag.SetValue(g,true);found++;
                } catch {g.enabled=false;throw;}
            }
        }
        Assert.AreEqual(1,found,"Expected one isolated Drift in the loaded Harbor scene");
    }
}
public class Harbor : IsolatedHarborFixture {
    static object Get(object target,string key)=>target.GetType().GetField(key).GetValue(target);
    static void Set(object target,string key,object val)=>target.GetType().GetField(key).SetValue(target,val);
    [UnityTest] public IEnumerator FixtureBootUsesInMemoryProfile() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        object Field(string key)=>g.GetType().GetField(key,priv).GetValue(g);
        Assert.AreEqual(true,Field("fixtureProfile"));
        Assert.AreEqual("",Get(Field("prefs"),"nick"),"The fixture must start with a fresh nickname");
        Assert.NotNull(Field("logbook"));
        Assert.IsNull(Field("bookPath"),"No path to a real journal should be assigned");
        Assert.IsNull(Field("signIn"),"Boot must skip interactive sign-in");
    }
    [UnityTest] public IEnumerator VoyageMapShowsHeadingWithAndWithoutSquidArt() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");var t=g.GetType();
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        t.GetMethod("Embark",priv).Invoke(g,null);
        var me=Get(g,"me");var ui=t.GetField("ui",priv).GetValue(g);var ut=ui.GetType();
        var skin=(IDictionary)ut.GetField("skin",priv).GetValue(ui);
        Assert.IsTrue(skin.Contains("box") && skin.Contains("star") && skin.Contains("chest") && skin.Contains("squid"));
        var sprite=skin["squid"];var originalYaw=Get(me,"yaw");
        try {
            foreach(bool art in new[]{true,false}) {
                if(!art) skin.Remove("squid");
                foreach(float yaw in new[]{0f,90f,180f,270f}) {
                    Set(me,"yaw",yaw);
                    ut.GetMethod("Begin").Invoke(ui,null);t.GetMethod("SeaMap",priv).Invoke(g,null);ut.GetMethod("End").Invoke(ui,null);
                    var pointer=g.GetComponentsInChildren<UnityEngine.UI.Text>().Single(l=>l.enabled && l.text=="▲").rectTransform;
                    Assert.That(Mathf.Abs(Mathf.DeltaAngle(-yaw,pointer.localEulerAngles.z)),Is.LessThan(.1f));
                    var pos=(Vector3)me.GetType().GetProperty("Pos").GetValue(me);
                    var center=new Vector2(492+10.6f*pos.x-640,360-361+10.6f*pos.z);
                    var facing=new Vector2(Mathf.Sin(yaw*Mathf.Deg2Rad),Mathf.Cos(yaw*Mathf.Deg2Rad));
                    Assert.That(Vector2.Distance(pointer.anchoredPosition,center+(art?21.2f:0f)*facing),Is.LessThan(.1f));
                }
            }
        } finally {skin["squid"]=sprite;Set(me,"yaw",originalYaw);}
    }
    [UnityTest] public IEnumerator LoadingUsesCurrentLanguage() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var prefs=g.GetType().GetField("prefs",priv).GetValue(g);
        var curtain=g.GetType().GetField("curtain",priv).GetValue(g);
        var go=curtain.GetType().GetMethod("Go");
        var busy=curtain.GetType().GetProperty("Busy");
        var label=g.transform.Find("Loading/Backdrop/Loading text").GetComponent<UnityEngine.UI.Text>();
        bool original=(bool)Get(prefs,"english");
        try {
            foreach(bool english in new[]{false,true}) {
                Set(prefs,"english",english);
                go.Invoke(curtain,new object[]{(Action)(()=>{})});
                var captions=label.transform.parent.GetComponentsInChildren<UnityEngine.UI.Text>().Select(t=>t.text);
                Assert.IsTrue(captions.Any(s=>s.StartsWith(Application.productName)));
                Assert.That(label.text,Does.EndWith(english?"LOADING":"불러오는 중"));
                float deadline=Time.realtimeSinceStartup+3;
                while((bool)busy.GetValue(curtain) && Time.realtimeSinceStartup<deadline) yield return null;
                Assert.IsFalse((bool)busy.GetValue(curtain),"Loading transition did not finish");
            }
        } finally {Set(prefs,"english",original);}
    }
    [UnityTest] public IEnumerator PauseFreezesOfflineMovementEffects() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var t=g.GetType();var fx=t.GetField("splashes",priv).GetValue(g);
        if(fx==null) Assert.Ignore("This effect integration test needs a graphics device.");
        Set(g,"soloTest",true);t.GetMethod("LocalGame").Invoke(g,null);
        var phase=t.GetField("phase");phase.SetValue(g,Enum.Parse(phase.FieldType,"Live"));
        var me=Get(g,"me");
        Set(me,"velocity",Vector3.forward*4);Set(me,"grounded",true);
        var form=me.GetType().GetField("form");form.SetValue(me,Enum.Parse(form.FieldType,"Flow"));
        var back=t.GetMethod("Back",priv);back.Invoke(g,null); // offline Pause, no further pilot ticks
        Assert.AreEqual("Pause",t.GetProperty("Shown",priv).GetValue(g).ToString());
        var f=fx.GetType();
        var step=(float[])f.GetField("step",priv).GetValue(fx);step[0]=0;
        f.GetMethod("Splash").Invoke(fx,new object[]{((Transform)Get(me,"root")).position,1,1,0f});
        var beads=(Array)f.GetField("beads",priv).GetValue(fx);
        float Life(int i)=>(float)Get(beads.GetValue(i),"life");
        int slot=Enumerable.Range(0,beads.Length).First(i=>Life(i)>0);
        float initial=Life(slot);var next=f.GetField("next",priv);var before=next.GetValue(fx);
        yield return null;yield return null;
        Assert.AreEqual(0f,step[0],"Frozen velocity must not schedule another footstep");
        Assert.AreEqual(before,next.GetValue(fx),"A paused swimmer must not emit new wakes");
        Assert.AreEqual(initial,Life(slot),"Existing droplets should remain frozen behind Pause");
        back.Invoke(g,null); // resume real offline play
        yield return null;yield return null;
        Assert.Less(Life(slot),initial,"Existing droplets should continue on resume");
    }
    [UnityTest] public IEnumerator PracticeKits() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        g.GetType().GetMethod("StartPractice",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(g,null);
        yield return new WaitForSecondsRealtime(.59f);
        var p=Get(g,"me");
        var cfg=Get(g,"cfg");
        Assert.AreEqual(8,((Array)Get(cfg,"kits")).Length);
        var cmd=Activator.CreateInstance(g.GetType().Assembly.GetType("Orders"));
        for(int i=0;i<8;i++) {
            Set(p,"kit",i);Set(p,"cooldown",0f);Set(p,"tank",100f);Set(p,"rounds",0);Set(p,"charge",0f);
            Set(cmd,"shoot",true);Set(g,"forced",cmd);
            yield return new WaitForSeconds(i==2||i==4?1:.23f);
            Set(cmd,"shoot",false);Set(g,"forced",cmd);yield return new WaitForSeconds(.15f);
            Assert.Less((float)Get(p,"tank"),100,"kit "+i);
        }
        Set(cmd,"sub",true);Set(g,"forced",cmd);
        yield return null;
        Set(cmd,"sub",false);Set(cmd,"special",true);Set(p,"meter",1f);Set(g,"forced",cmd);
        yield return new WaitForSeconds(.1f);
        Assert.AreEqual(1,Get(p,"uses"));
        Set(cmd,"special",false);Set(cmd,"travel",1);Set(g,"forced",cmd);
        yield return new WaitForSeconds(.2f);
        Assert.Greater((float)Get(p,"flight"),0);
        Set(cmd,"travel",0);Set(g,"forced",cmd);
        yield return new WaitForSeconds(1.6f);
        Assert.AreEqual(0f,Get(p,"flight"));
        Debug.Log("DRIFT 8 kits, special and return flight");
    }
    [UnityTest] public IEnumerator RespawnHudDistinguishesEnemyInkFromFalling() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");var t=g.GetType();
        t.GetMethod("LocalGame").Invoke(g,null);
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var me=Get(g,"me");int team=(int)Get(me,"team");
        var enemy=((IList)Get(g,"crew")).Cast<object>().First(p=>(int)Get(p,"team")!=team);
        var respawn=t.GetMethod("Respawn",priv);var tick=t.GetMethod("TickPilot",priv);
        var warp=me.GetType().GetMethod("Warp");var orders=Activator.CreateInstance(t.Assembly.GetType("Orders"));
        var prefs=t.GetField("prefs",priv).GetValue(g);var language=Get(prefs,"english");
        var ui=t.GetField("ui",priv).GetValue(g);var phase=t.GetField("phase");
        phase.SetValue(g,Enum.Parse(phase.FieldType,"Live"));
        void Expect(bool en,string cause) {
            Set(prefs,"english",en);ui.GetType().GetMethod("Begin").Invoke(ui,null);
            t.GetMethod("DrawHUD",priv).Invoke(g,null);ui.GetType().GetMethod("End").Invoke(ui,null);
            Assert.Greater((float)Get(me,"dead"),0f);
            CollectionAssert.Contains(g.GetComponentsInChildren<UnityEngine.UI.Text>().Where(l=>l.enabled).Select(l=>l.text).ToArray(),cause);
        }
        try {
            var field=Get(g,"field");var at=new Vector3(0,.02f,-4);
            Assert.IsTrue(Physics.Raycast(at+Vector3.up,Vector3.down,out var floor,3,1));
            field.GetType().GetMethod("Splat",new[]{typeof(RaycastHit),typeof(int),typeof(float)})
                .Invoke(field,new object[]{floor,3-team,1f});
            warp.Invoke(me,new object[]{at});Set(me,"hp",.1f);Set(me,"shield",0f);
            tick.Invoke(g,new object[]{me,orders,.1f});
            Expect(true,"Downed by enemy ink");Expect(false,"상대 잉크에 쓰러짐");
            respawn.Invoke(g,new[]{me});Assert.AreEqual(-1,Get(me,"killer"));
            warp.Invoke(me,new object[]{Vector3.down*5});tick.Invoke(g,new object[]{me,orders,.1f});
            Expect(true,"Out of bounds");Expect(false,"경기장 이탈");
            respawn.Invoke(g,new[]{me});Set(me,"shield",0f);
            t.GetMethod("Hurt",priv).Invoke(g,new object[]{me,enemy,150f});
            Expect(true,"Tagged by  /  "+Get(enemy,"name"));
            Assert.AreEqual(Get(enemy,"id"),Get(me,"killer"));
        } finally {Set(prefs,"english",language);}
    }
    [UnityTest] public IEnumerator RespawnStartsWithFreshSignalsAndSeed() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");var t=g.GetType();
        Set(g,"soloTest",true);t.GetMethod("LocalGame").Invoke(g,null);
        var me=Get(g,"me");var cfg=Get(g,"cfg");var phase=t.GetField("phase");
        phase.SetValue(g,Enum.Parse(phase.FieldType,"Live"));Set(g,"remaining",60f);
        var cmd=Activator.CreateInstance(t.Assembly.GetType("Orders"));
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var tick=t.GetMethod("TickRound",priv);
        void Tick(float dt)=>tick.Invoke(g,new object[]{dt});
        void Input(int ping,bool seed) {Set(cmd,"ping",ping);Set(cmd,"sub",seed);Set(g,"forced",cmd);}
        try {
            Input(1,true);Tick(.02f);
            Assert.AreEqual(1,Get(me,"signal"));Assert.Greater((float)Get(me,"signalTime"),1f);
            Assert.Greater((float)Get(me,"subtime"),0f);
            Set(me,"hit",.13f);Set(me,"flash",.21f);
            Input(0,false);
            me.GetType().GetMethod("Warp").Invoke(me,new object[]{Vector3.down*8});
            Tick(.02f);Assert.Greater((float)Get(me,"dead"),0f);
            Tick((float)Get(cfg,"respawn"));
            Assert.AreEqual(0f,Get(me,"dead"));Assert.AreEqual(1,Get(me,"downs"));
            Assert.AreEqual(0f,Get(me,"signalTime"),"A previous-life call must not be shown at spawn");
            Assert.AreEqual(0f,Get(me,"hit"));Assert.AreEqual(0f,Get(me,"flash"));
            float full=(float)Get(cfg,"capacity");Assert.AreEqual(full,Get(me,"tank"));
            Input(2,true);Tick(.02f);
            Assert.AreEqual(2,Get(me,"signal"),"First-frame ping must not be throttled by the old call");
            Assert.Less((float)Get(me,"tank"),full,"A fresh pilot must be able to use the seed immediately");
        } finally {Set(g,"forced",null);}
    }
    [UnityTest] public IEnumerator CpuRouteStopsAtLastSafeCell() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        var t=game.GetType();t.GetMethod("LocalGame").Invoke(game,null);
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var paths=t.GetField("walkways",priv).GetValue(game);
        Assert.IsNotNull(paths);
        var nearest=paths.GetType().GetMethod("Nearest");var find=paths.GetType().GetMethod("Find");
        Vector3 Next(Vector3 start,Vector3 goal) {
            object[] args={start,goal,Vector3.zero};
            Assert.AreEqual(true,find.Invoke(paths,args));
            return (Vector3)args[2];
        }
        // The navigation grid's outer rim isn't walkable. Replan from the closest safe cell.
        var outside=new Vector3(18,0,26.5f);
        var safe=(Vector3)nearest.Invoke(paths,new object[]{outside});
        Assert.Greater((outside-safe).sqrMagnitude,.01f);
        Assert.AreEqual(safe,Next(safe,outside),"Reaching the safe edge must not redirect the bot off the walkway");
        var fine=safe+Vector3.right*.05f;
        Assert.AreEqual(fine,Next(safe,fine),"A reachable point inside the cell keeps its exact position");
    }
    [UnityTest] public IEnumerator RoundTrip() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        g.GetType().GetMethod("LocalGame").Invoke(g,null);
        var p=Get(g,"me");
        var root=(Transform)Get(p,"root");
        var start=root.position;
        var ctrl=Activator.CreateInstance(g.GetType().Assembly.GetType("Orders"));
        Set(ctrl,"move",Vector2.up);Set(ctrl,"shoot",true);Set(g,"forced",ctrl);
        yield return new WaitForSeconds(.2f);
        Assert.AreEqual(start,root.position);
        Set(g,"remaining",.02f);
        yield return new WaitForSeconds(.3f);
        Assert.AreNotEqual(start,root.position);
        p.GetType().GetMethod("Warp").Invoke(p,new object[]{Vector3.down*5});
        yield return null;
        Assert.Greater((float)Get(p,"dead"),0f);
        Set(p,"dead",.015f);
        yield return new WaitForSeconds(.12f);
        Assert.AreEqual(100f,Get(p,"hp"));
        Assert.IsTrue(root.gameObject.activeSelf);
        Set(g,"remaining",.025f);
        yield return new WaitForSeconds(.2f);
        var finish=root.position;
        var counts=(int[])Get(Get(g,"field"),"count");
        int painted=counts[1];
        Assert.Greater(painted,0);
        yield return new WaitForSeconds(1.7f);
        Assert.AreEqual("Score",Get(g,"phase").ToString());
        Assert.AreEqual(painted,counts[1]);
        Assert.AreEqual(finish,root.position);
    }
    [UnityTest] public IEnumerator TravelOnlyTargetsLandedAllies() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        var type=g.GetType();
        type.GetMethod("LocalGame").Invoke(g,null);
        var me=Get(g,"me");
        var pilots=((IList)Get(g,"crew")).Cast<object>().ToArray();
        var ally=pilots.First(q=>q!=me && (int)Get(q,"team")==(int)Get(me,"team"));
        foreach(var pilot in pilots) Set(pilot,"grounded",pilot==me);
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var choose=type.GetMethod("SelectTravel",priv);var travel=type.GetMethod("Travel",priv);
        int Choose(int delta,bool confirm=true)=>(int)choose.Invoke(g,new object[]{delta,confirm});
        void Launch(object pilot,int option)=>travel.Invoke(g,new object[]{pilot,option});
        int allyOption=(int)Get(ally,"id")+2;
        Assert.AreEqual(1,Choose(1),"Only the home pad is available while teammates are airborne");
        Launch(me,allyOption);
        Assert.AreEqual(0f,Get(me,"flight"),"Reject an ordinary airborne ally as well");
        Set(ally,"grounded",true);
        Assert.AreEqual(allyOption,Choose(1));
        Launch(ally,1);
        float duration=(float)Get(ally,"flight");
        Assert.Greater(duration,0);
        var fly=type.GetMethod("Fly",priv);
        fly.Invoke(g,new object[]{ally,duration*.5f});
        Assert.AreEqual(0,Choose(0),"Losing the selected target must cancel this confirm, not send the player home");
        Launch(me,allyOption);
        Assert.AreEqual(0f,Get(me,"flight"),"Reject a stale request for a teammate already in flight");
        Assert.AreEqual(1,Choose(1),"Explicitly selecting home can still launch to it");
        fly.Invoke(g,new object[]{ally,duration});
        Set(ally,"grounded",true);
        Assert.AreEqual(allyOption,Choose(1));
        Set(ally,"grounded",false);
        Choose(0,false);Choose(0,false); // map stays open while the selected ally departs
        Assert.AreEqual(0,Choose(0),"A later confirm must not silently redirect to home");
        Set(ally,"grounded",true);
        Assert.AreEqual(0,Choose(0),"Landing again must not silently restore an invalidated selection");
        Choose(1,false);
        Assert.AreEqual(1,Choose(0),"After deliberate navigation the home pad works normally");
        int picked=Choose(1);
        Assert.AreEqual(allyOption,picked);
        Launch(me,picked);
        Assert.Greater((float)Get(me,"flight"),0f,"An ally can be targeted again after landing");
    }
    [UnityTest] public IEnumerator ScoreboardExplainsObjectiveFinishes() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        var t=g.GetType();
        Set(g,"soloTest",true);t.GetMethod("LocalGame").Invoke(g,null);
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var rule=t.GetField("rule",priv);var phase=t.GetField("phase");
        var prefs=t.GetField("prefs",priv).GetValue(g);var ui=t.GetField("ui",priv).GetValue(g);
        var tally=(int[])Get(g,"tally");var cells=(int[])Get(Get(g,"field"),"count");
        var oldRule=rule.GetValue(g);var oldPhase=phase.GetValue(g);var oldLanguage=Get(prefs,"english");
        int total=cells[0],ca=cells[1],cb=cells[2],ta=tally[1],tb=tally[2];
        var age=t.GetField("phaseAt",priv);var oldAt=age.GetValue(g);
        var skin=(IDictionary)ui.GetType().GetField("skin",priv).GetValue(ui);
        var savedWin=skin["ribbon_team"];var savedEnd=skin["ribbon_win"];
        string[] Frame(string mode,string state,int a,int b,bool english=true) {
            age.SetValue(g,Time.unscaledTime-2f); // Draw the settled values, not their entrance animation.
            rule.SetValue(g,Enum.Parse(rule.FieldType,mode));phase.SetValue(g,Enum.Parse(phase.FieldType,state));
            Set(prefs,"english",english);tally[1]=a;tally[2]=b;
            ui.GetType().GetMethod("Begin").Invoke(ui,null);
            t.GetMethod("DrawHUD",priv).Invoke(g,null);
            ui.GetType().GetMethod("End").Invoke(ui,null);
            return g.GetComponentsInChildren<UnityEngine.UI.Text>().Where(v=>v.enabled).Select(v=>v.text).ToArray();
        }
        // Check the actual rectangles produced by DrawHUD. Disable only the decorative border
        // sprite during measurement so its transparent outset doesn't inflate the body bounds.
        void CheckBars(string mode,int scoreA,int scoreB,float fractionA,float fractionB) {
            var border=skin["bar_box"];skin.Remove("bar_box");
            var time=Get(g,"remaining");Set(g,"remaining",0f);
            try {
                foreach(bool end in new[]{true,false}) {
                    bool styled=end ? skin.Contains("ribbon_win") && skin.Contains("box") :
                        skin.Contains("ribbon_team") && skin.Contains("ribbon_team_lose") && skin.Contains("box") && skin.Contains("splat_team");
                    Frame(mode,end?"End":"Score",scoreA,scoreB);
                    float x=end?(styled?360:345):(styled?410:423),y=end?(styled?386:395):(styled?188:155);
                    float w=end?(styled?560:590):(styled?804:778),h=end?(styled?26:18):(styled?24:16);
                    var bars=g.GetComponentsInChildren<UnityEngine.UI.Image>().Where(i=>i.enabled)
                        .Select(i=>i.rectTransform).Where(rt=>Mathf.Abs(rt.anchoredPosition.y-(360-y-h/2))<.01f &&
                            Mathf.Abs(rt.sizeDelta.y-h)<.01f).OrderBy(rt=>rt.GetSiblingIndex()).ToArray();
                    Assert.AreEqual(1+(fractionA>0?1:0)+(fractionB>0?1:0),bars.Length,mode+" "+(end?"end":"result"));
                    int n=0;
                    void Segment(float left,float width) {
                        var rt=bars[n++];
                        Assert.That(rt.sizeDelta.x,Is.EqualTo(width).Within(.01f));
                        Assert.That(rt.anchoredPosition.x,Is.EqualTo(left+width/2-640).Within(.01f));
                    }
                    Segment(x,w);
                    if(fractionA>0) Segment(x,w*fractionA);
                    if(fractionB>0) Segment(x+w-w*fractionB,w*fractionB);
                }
            } finally {Set(g,"remaining",time);if(border!=null) skin["bar_box"]=border;}
        }
        try {
            for(int pass=0;pass<2;pass++) {
            if(pass==1) {skin.Remove("ribbon_team");skin.Remove("ribbon_win");} // Exercise fallback as well.
            CheckBars("Courier",0,0,0,0);
            CheckBars("Courier",10,2,.05f,.01f);  // relative to the 200-point goal, not to 12
            CheckBars("Courier",180,120,.6f,.4f); // combined score above goal: no overlap
            cells[0]=1000;cells[1]=100;cells[2]=50;
            CheckBars("Turf",0,0,.1f,.05f);       // 85% unpainted

            CollectionAssert.Contains(Frame("Courier","End",0,200),"TARGET MET!");
            rule.SetValue(g,Enum.Parse(rule.FieldType,"Zone"));
            int target=(int)t.GetProperty("goalScore",priv).GetValue(g);
            CollectionAssert.Contains(Frame("Zone","End",target,0,false),"목표 달성!");
            CollectionAssert.Contains(Frame("Zone","End",target-1,0),"TIME UP!");
            CollectionAssert.Contains(Frame("Turf","End",0,0,false),"시간 종료!");
            cells[1]=1000;cells[2]=1001;
            var lost=Frame("Courier","Score",21,21);
            CollectionAssert.Contains(lost,"Defeat");
            CollectionAssert.Contains(lost,"Tiebreak · Painted cells    A 1000   /   B 1001");
            cells[1]=1001;
            var draw=Frame("Zone","Score",7,7,false);
            CollectionAssert.Contains(draw,"무승부");
            CollectionAssert.Contains(draw,"동점 판정 · 칠한 칸 수    A 1001   /   B 1001");
            Assert.IsFalse(Frame("Courier","Score",4,3).Any(s=>s.StartsWith("Tiebreak")));
            // A real one-cell lead must still be visible when both turf labels round to 12.34%.
            cells[0]=100000;cells[1]=12342;cells[2]=12341;
            var close=Frame("Turf","Score",0,0);
            string rounded=12.34f.ToString("0.00")+"%";
            Assert.IsTrue(close.Contains(rounded+"    /    "+rounded) || close.Count(s=>s==rounded)>=2,
                "Both teams must show their settled percentages");
            Assert.IsTrue(close.Contains("Victory") || close.Contains("Victory!"));
            CollectionAssert.Contains(close,"Painted cells    A 12342   /   B 12341");
            cells[2]=12343;
            var closeKo=Frame("Turf","Score",0,0,false);
            CollectionAssert.Contains(closeKo,"패배");
            CollectionAssert.Contains(closeKo,"칠한 칸 수    A 12342   /   B 12343");
            cells[2]=cells[1];
            var exactDraw=Frame("Turf","Score",0,0);
            CollectionAssert.Contains(exactDraw,"Draw");
            Assert.IsFalse(exactDraw.Any(s=>s.Contains("Painted cells")));
            cells[2]=22000;
            Assert.IsFalse(Frame("Turf","Score",0,0).Any(s=>s.Contains("Painted cells")));
            }
        } finally {
            if(savedWin!=null) skin["ribbon_team"]=savedWin;
            if(savedEnd!=null) skin["ribbon_win"]=savedEnd;
            age.SetValue(g,oldAt);
            cells[0]=total;cells[1]=ca;cells[2]=cb;tally[1]=ta;tally[2]=tb;
            Set(prefs,"english",oldLanguage);phase.SetValue(g,oldPhase);rule.SetValue(g,oldRule);
        }
    }
    [UnityTest] public IEnumerator OnlyPaintDueByTheBuzzerCounts() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var g=GameObject.Find("Harbor").GetComponent("Drift");
        var type=g.GetType();
        Set(g,"soloTest",true);type.GetMethod("LocalGame").Invoke(g,null);
        Set(g,"forced",Activator.CreateInstance(type.Assembly.GetType("Orders")));
        const System.Reflection.BindingFlags priv=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var tick=type.GetMethod("TickRound",priv);
        void Tick(float dt)=>tick.Invoke(g,new object[]{dt});
        Tick((float)Get(g,"remaining"));
        Assert.AreEqual("Live",Get(g,"phase").ToString());

        var p=Get(g,"me");var field=Get(g,"field");
        var queue=type.GetMethod("Queue",priv);
        var read=field.GetType().GetMethod("Read",new[]{typeof(RaycastHit)});
        void QueueAt(float z,float delay)=>queue.Invoke(g,new object[]{p,new Vector3(0,0,z),.8f,0f,delay,false});
        int OwnerAt(float z) {
            Assert.IsTrue(Physics.Raycast(new Vector3(0,2,z),Vector3.down,out var floor,4,1));
            return (int)read.Invoke(field,new object[]{floor});
        }
        Assert.AreEqual(0,OwnerAt(-4));Assert.AreEqual(0,OwnerAt(4));
        QueueAt(-4,.01f);QueueAt(4,.04f);
        Set(g,"remaining",.025f);Tick(.1f);
        Assert.AreEqual("End",Get(g,"phase").ToString());
        Assert.AreEqual(1,OwnerAt(-4),"Paint due before the buzzer must count");
        Assert.AreEqual(0,OwnerAt(4),"A long frame must not count late paint");
        Tick(2);
        Assert.AreEqual("Score",Get(g,"phase").ToString());
        Assert.AreEqual(0,OwnerAt(4));
    }
    [UnityTest] public IEnumerator PaintAndClimb() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        Set(game,"soloTest",true);
        game.GetType().GetMethod("LocalGame").Invoke(game,null);
        Set(game,"remaining",.01f);
        yield return new WaitForSeconds(.1f);
        var p=Get(game,"me");
        var field=Get(game,"field");
        var ctrl=Activator.CreateInstance(game.GetType().Assembly.GetType("Orders"));
        Set(ctrl,"shoot",true);
        Set(game,"forced",ctrl);
        yield return new WaitForSeconds(.25f);
        var count=(int[])Get(field,"count");
        Assert.Greater(count[1],0);
        Assert.IsTrue(UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None).Any(t=>t.text.Contains("%")));
        var splat=field.GetType().GetMethod("Splat",new[]{typeof(RaycastHit),typeof(int),typeof(float)});
        Assert.IsTrue(Physics.Raycast(new Vector3(0,1,-4),Vector3.forward,out var wall,3,1));
        Assert.AreEqual(0,splat.Invoke(field,new object[]{wall,1,2f}));
        Assert.IsTrue(Physics.Raycast(new Vector3(0,1,-3),Vector3.down,out var ground,3,1));
        int first=(int)splat.Invoke(field,new object[]{ground,2,.8f});
        Assert.Greater(first,0);
        Assert.AreEqual(0,splat.Invoke(field,new object[]{ground,2,.8f}));
        Assert.AreEqual(first,splat.Invoke(field,new object[]{ground,1,.8f}));
        p.GetType().GetMethod("Warp").Invoke(p,new object[]{new Vector3(0,.02f,-3)});
        Set(p,"tank",5f);Set(ctrl,"shoot",false);Set(ctrl,"dive",true);Set(ctrl,"move",Vector2.up);
        Set(game,"forced",ctrl);
        bool climb=false;
        float top=0;
        var tr=(Transform)Get(p,"root");
        for(float t=0;t<1.02f;t+=Time.deltaTime) {
            yield return null;
            climb|=Get(p,"form").ToString()=="Climb";
            top=Mathf.Max(top,tr.position.y);
        }
        Debug.Log($"DRIFT cells {count[1]}/{count[0]}, climb={climb}, peak={top} tank={Get(p,"tank")}");
        Assert.IsTrue(climb);Assert.Greater(top,1.7f);Assert.Greater((float)Get(p,"tank"),5);
    }
}
