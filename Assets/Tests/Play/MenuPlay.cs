using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.SceneManagement;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using System.Collections;
using System.Reflection;
using System.Linq;
using UnityEngine.UI;
public class MenuPlay : IsolatedHarborFixture {
    Gamepad pad;
    IEnumerator Tap(GamepadButton key) {
        InputSystem.QueueStateEvent(pad,new GamepadState().WithButton(key));
        yield return null;yield return null;
        InputSystem.QueueStateEvent(pad,new GamepadState());
        yield return null;yield return null;
    }
    IEnumerator Click(Mouse mouse,RectTransform target,float fraction) {
        Rect r=target.rect;
        var point=RectTransformUtility.WorldToScreenPoint(null,target.TransformPoint(Mathf.Lerp(r.xMin,r.xMax,fraction),r.center.y,0));
        InputSystem.QueueStateEvent(mouse,new MouseState{position=point}.WithButton(MouseButton.Left));
        yield return null;yield return null;
        InputSystem.QueueStateEvent(mouse,new MouseState{position=point});
        yield return null;yield return null;
    }
    [UnityTest] public IEnumerator RoomListingShowsSessionAccessAndOccupancy() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var t=game.GetType();var prefs=t.GetField("prefs",priv).GetValue(game);
        var language=prefs.GetType().GetField("english");var rule=t.GetField("rule",priv);
        var oldLanguage=language.GetValue(prefs);var oldRule=rule.GetValue(game);
        var method=t.GetMethod("RoomListingDetails",priv);
        string Details(bool password,int capacity,int free)=>(string)method.Invoke(game,new object[]{password,capacity,free});
        try {
            foreach(var localRule in System.Enum.GetValues(rule.FieldType)) {
                rule.SetValue(game,localRule);
                language.SetValue(prefs,true);
                Assert.AreEqual("Password required    2/10",Details(true,10,8));
                Assert.AreEqual("No password    3/4",Details(false,4,1));
                language.SetValue(prefs,false);
                Assert.AreEqual("비밀번호 필요    2/10",Details(true,10,8));
                Assert.AreEqual("비밀번호 없음    3/4",Details(false,4,1));
            }
        } finally {language.SetValue(prefs,oldLanguage);rule.SetValue(game,oldRule);}
    }
    [UnityTest] public IEnumerator SettingsPointerTargets() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var type=game.GetType();
        var prefs=type.GetField("prefs",priv).GetValue(game);
        var sens=prefs.GetType().GetField("mouse");var fx=prefs.GetType().GetField("fx");
        var oldSens=sens.GetValue(prefs);var oldFx=fx.GetValue(prefs);
        var ui=type.GetField("ui",priv).GetValue(game);
        var skin=(IDictionary)ui.GetType().GetField("skin",priv).GetValue(ui);
        var stepper=skin["stepper"];var row=skin["row"];
        RectTransform Segment(string ko,string en)=>game.GetComponentsInChildren<Text>().First(v=>v.enabled &&
            (v.text==ko || v.text==en)).rectTransform;
        int Tab()=>(int)type.GetField("tab",priv).GetValue(game);
        RectTransform TopArt(string name)=>game.GetComponentsInChildren<Image>()
            .Where(v=>v.enabled && v.sprite && v.sprite.name==name).OrderByDescending(v=>v.transform.position.y).First().rectTransform;
        var mouse=InputSystem.AddDevice<Mouse>();
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            type.GetMethod("OpenSettings",priv).Invoke(game,null);
            yield return new WaitForSecondsRealtime(.3f);
            // Sample the visible track body, excluding its decorative sprite margins.
            yield return Click(mouse,TopArt("slider_track"),.04f);Assert.AreEqual(1,sens.GetValue(prefs));
            yield return Click(mouse,TopArt("slider_track"),.5f); Assert.AreEqual(13,sens.GetValue(prefs));
            yield return Click(mouse,TopArt("slider_track"),.96f);Assert.AreEqual(25,sens.GetValue(prefs));
            // Current skin shows one four-segment strip. Click the item, not its position in an old stepper.
            yield return Click(mouse,Segment("키","Keys"),.5f);Assert.AreEqual(3,Tab());
            yield return Click(mouse,Segment("조작","Controls"),.5f);Assert.AreEqual(0,Tab());
            // Also exercise the legacy skinned stepper and plain arrows.
            skin.Remove("row");yield return null;yield return null;
            yield return Click(mouse,TopArt("stepper_blank"),.1f);Assert.AreEqual(3,Tab());
            yield return Tap(GamepadButton.South);Assert.AreEqual(0,Tab(),"A advances even with the mouse over the left arrow");
            yield return Click(mouse,TopArt("stepper_blank"),.9f);Assert.AreEqual(1,Tab());
            yield return Click(mouse,TopArt("stepper_blank"),.9f);Assert.AreEqual(2,Tab());
            yield return Click(mouse,TopArt("slider_track"),.04f);Assert.AreEqual(0,fx.GetValue(prefs));
            yield return Click(mouse,TopArt("slider_track"),.04f);Assert.AreEqual(0,fx.GetValue(prefs),"Clicking mute again must not increment");
            yield return Click(mouse,TopArt("slider_track"),.96f);Assert.AreEqual(10,fx.GetValue(prefs));

            skin.Remove("stepper");yield return null;yield return null;
            var plainLeft=game.GetComponentsInChildren<Text>().Where(v=>v.enabled && v.text=="‹")
                .OrderByDescending(v=>v.transform.position.y).First();
            yield return Click(mouse,plainLeft.rectTransform,.5f);Assert.AreEqual(1,Tab());
        } finally {
            if(row!=null) skin["row"]=row;
            if(stepper!=null) skin["stepper"]=stepper;
            sens.SetValue(prefs,oldSens);fx.SetValue(prefs,oldFx);
            InputSystem.RemoveDevice(pad);InputSystem.RemoveDevice(mouse);
        }
    }
    [UnityTest] public IEnumerator BindingAKeyDoesNotAlsoNavigate() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");var t=game.GetType();
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        int State(string name)=>(int)t.GetField(name,priv).GetValue(game);
        var prefs=t.GetField("prefs",priv).GetValue(game);
        var binds=(string[])prefs.GetType().GetField("bindings").GetValue(prefs);
        var original=(string[])binds.Clone();
        pad=InputSystem.AddDevice<Gamepad>();
        var kb=InputSystem.AddDevice<Keyboard>();var mouse=InputSystem.AddDevice<Mouse>();
        try {
            t.GetMethod("OpenSettings",priv).Invoke(game,null);
            yield return new WaitForSecondsRealtime(.3f);
            yield return Tap(GamepadButton.DpadLeft);Assert.AreEqual(3,State("tab"));
            yield return Tap(GamepadButton.DpadDown);yield return Tap(GamepadButton.South);
            Assert.AreEqual(0,State("capture")); // Jump binding
            var controls=game.GetComponentsInChildren<Text>().First(v=>v.enabled && (v.text=="조작" || v.text=="Controls"));
            yield return Click(mouse,controls.rectTransform,.5f);
            Assert.AreEqual(3,State("tab"),"A click outside the binding cannot hide an armed capture");
            Assert.AreEqual(1,State("focus"));
            InputSystem.QueueStateEvent(kb,new KeyboardState(Key.DownArrow));
            yield return new WaitForSecondsRealtime(.55f);
            Assert.AreEqual(kb.downArrowKey.name,binds[0]);Assert.AreEqual(-1,State("capture"));
            Assert.AreEqual(1,State("focus"),"The captured arrow is not also a menu movement, even held");
            InputSystem.QueueStateEvent(kb,new KeyboardState());yield return null;yield return null;
            yield return Tap(GamepadButton.DpadDown);Assert.AreEqual(2,State("focus"));
            yield return Tap(GamepadButton.South);Assert.AreEqual(1,State("capture"));
            yield return Tap(GamepadButton.East);
            Assert.AreEqual(-1,State("capture"));Assert.AreEqual(3,State("tab"));
            Assert.AreEqual("Settings",t.GetProperty("Shown",priv).GetValue(game).ToString());
        } finally {
            original.CopyTo(binds,0);
            InputSystem.RemoveDevice(mouse);InputSystem.RemoveDevice(kb);InputSystem.RemoveDevice(pad);
        }
    }
    [UnityTest] public IEnumerator ClosingFieldGuideRestoresItsLauncher() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");var t=game.GetType();
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var go=t.GetMethod("Go",priv);
        string PageName()=>t.GetProperty("Shown",priv).GetValue(game).ToString();
        int Focus()=>(int)t.GetField("focus",priv).GetValue(game);
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            foreach(string page in new[]{"Chart","Workshop"}) {
                go.Invoke(game,new[]{System.Enum.Parse(go.GetParameters()[0].ParameterType,page)});
                yield return null;yield return null;
                if(page=="Chart") {
                    for(int i=0;i<3;i++) yield return Tap(GamepadButton.DpadDown);
                } else {
                    yield return Tap(GamepadButton.DpadDown);yield return Tap(GamepadButton.DpadRight);
                }
                int launcher=page=="Chart"?3:4;
                Assert.AreEqual(launcher,Focus());
                foreach(var close in new[]{GamepadButton.East,GamepadButton.South}) {
                    yield return Tap(GamepadButton.South);Assert.AreEqual("HowTo",PageName());
                    yield return Tap(close);Assert.AreEqual(page,PageName());
                    Assert.AreEqual(launcher,Focus(),"Returning must not select a different action");
                }
            }
        } finally {InputSystem.RemoveDevice(pad);}
    }
    [UnityTest] public IEnumerator WorkshopUpgradesTheChosenGadget() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var t=game.GetType();var log=t.GetField("logbook",priv);var health=t.GetField("saveHealth",priv);
        var prefs=t.GetField("prefs",priv).GetValue(game);var language=prefs.GetType().GetField("english");
        var oldLanguage=language.GetValue(prefs);
        var oldBook=log.GetValue(game);var oldHealth=health.GetValue(game);
        var book=System.Activator.CreateInstance(log.FieldType);var fields=book.GetType();
        var parts=fields.GetField("parts");var equipped=fields.GetField("gadget");
        var levels=(int[])fields.GetField("tuning").GetValue(book);
        int Focus()=>(int)t.GetField("focus",priv).GetValue(game);
        bool NamesTarget(string ko,string en)=>game.GetComponentsInChildren<Text>().Any(v=>v.enabled &&
            (v.text.StartsWith("강화  "+ko) || v.text.StartsWith("Upgrade  "+en)));
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            // Isolate both the balance and actual player save in an interactive Editor run.
            health.SetValue(game,"newer");log.SetValue(game,book);
            parts.SetValue(book,6);equipped.SetValue(book,1);
            var go=t.GetMethod("Go",priv);
            go.Invoke(game,new[]{System.Enum.Parse(go.GetParameters()[0].ParameterType,"Chart")});
            yield return null;yield return null;
            yield return Tap(GamepadButton.DpadDown);yield return Tap(GamepadButton.South);
            Assert.AreEqual("Workshop",t.GetProperty("Shown",priv).GetValue(game).ToString());
            Assert.AreEqual(1,Focus(),"Start on the equipped shield, not the first card");
            yield return Tap(GamepadButton.DpadDown);
            Assert.AreEqual(3,Focus());Assert.IsTrue(NamesTarget("조개 방패","Shell shield"));
            yield return Tap(GamepadButton.South);
            CollectionAssert.AreEqual(new[]{0,1,0},levels);Assert.AreEqual(3,parts.GetValue(book));
            // The next upgrade costs five, but the player only needs two more parts.
            language.SetValue(prefs,false);yield return null;yield return null;
            Assert.IsTrue(game.GetComponentsInChildren<Text>().Any(v=>v.enabled && v.text=="강화  조개 방패  ·  부품 5 (2개 부족)"));
            language.SetValue(prefs,true);yield return null;yield return null;
            Assert.IsTrue(game.GetComponentsInChildren<Text>().Any(v=>v.enabled && v.text=="Upgrade  Shell shield  ·  Parts 5 (2 short)"));
            yield return Tap(GamepadButton.South);
            CollectionAssert.AreEqual(new[]{0,1,0},levels);Assert.AreEqual(3,parts.GetValue(book));

            yield return Tap(GamepadButton.DpadUp);Assert.AreEqual(1,Focus());
            yield return Tap(GamepadButton.DpadLeft);Assert.AreEqual(0,Focus());
            yield return Tap(GamepadButton.DpadDown);
            yield return Tap(GamepadButton.DpadRight);Assert.AreEqual(4,Focus());
            yield return Tap(GamepadButton.DpadLeft);Assert.AreEqual(3,Focus());
            Assert.IsTrue(NamesTarget("청음기","Sonar"));yield return Tap(GamepadButton.South);
            CollectionAssert.AreEqual(new[]{1,1,0},levels);Assert.AreEqual(0,parts.GetValue(book));
            Assert.AreEqual(1,equipped.GetValue(book),"Inspecting/upgrading does not equip another gadget");
        } finally {
            language.SetValue(prefs,oldLanguage);log.SetValue(game,oldBook);health.SetValue(game,oldHealth);InputSystem.RemoveDevice(pad);
        }
    }
    [UnityTest] public IEnumerator MovementDoesNotNavigateMenus() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var type=game.GetType();
        string Where()=>type.GetProperty("Shown",priv).GetValue(game).ToString();
        int State(string name)=>(int)type.GetField(name,priv).GetValue(game);
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            type.GetMethod("StartPractice",priv).Invoke(game,null);
            var curtain=type.GetField("curtain",priv).GetValue(game);
            var busy=curtain.GetType().GetProperty("Busy");
            float until=Time.realtimeSinceStartup+5;
            while((bool)busy.GetValue(curtain) && Time.realtimeSinceStartup<until) yield return null;
            Assert.IsFalse((bool)busy.GetValue(curtain));Assert.AreEqual("Play",Where());

            var moving=new GamepadState{leftStick=Vector2.down};
            InputSystem.QueueStateEvent(pad,moving);yield return null;yield return null;
            Assert.AreEqual(0,State("heldDir"),"Walking must not arm menu-repeat or play its button cue");
            var pausing=moving;
            InputSystem.QueueStateEvent(pad,pausing.WithButton(GamepadButton.Start));yield return null;yield return null;
            Assert.AreEqual("Pause",Where());
            InputSystem.QueueStateEvent(pad,moving);yield return new WaitForSecondsRealtime(.55f);
            Assert.AreEqual(0,State("focus"),"Holding movement through pause must leave Resume selected");

            InputSystem.QueueStateEvent(pad,new GamepadState());yield return null;yield return null;
            yield return Tap(GamepadButton.DpadDown);
            Assert.AreEqual(1,State("focus"),"A fresh direction after release must still navigate");
            yield return Tap(GamepadButton.East);
            Assert.AreEqual("Play",Where());
        } finally {InputSystem.RemoveDevice(pad);}
    }
    [UnityTest] public IEnumerator HotPluggedKeyboardEntersText() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=(Behaviour)GameObject.Find("Harbor").GetComponent("Drift");
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var t=game.GetType();string submitted=null;
        t.GetMethod("Edit",priv).Invoke(game,new object[]{"Name","",12,(System.Action<string>)(s=>submitted=s)});
        var editing=t.GetField("editing",priv);var typed=t.GetField("typed",priv);
        var keyboard=InputSystem.AddDevice<Keyboard>(); // the text field is already open
        Keyboard second=null;
        try {
            InputSystem.QueueTextEvent(keyboard,'한');yield return null;yield return null;
            Assert.AreEqual("한",editing.GetValue(game),"The first character after connection must reach the open field");
            second=InputSystem.AddDevice<Keyboard>();
            game.enabled=false; // the first keyboard is no longer current
            InputSystem.QueueTextEvent(keyboard,'X');yield return null;yield return null;
            Assert.AreEqual("",typed.GetValue(game),"Disabled text entry must not receive events on an older keyboard");
            game.enabled=true;
            InputSystem.RemoveDevice(keyboard);InputSystem.AddDevice(keyboard);
            InputSystem.QueueTextEvent(keyboard,'글');yield return null;yield return null;
            Assert.AreEqual("한글",editing.GetValue(game),"Reconnecting must not drop or duplicate characters");
            InputSystem.QueueStateEvent(keyboard,new KeyboardState(Key.Enter));
            yield return null;yield return null;
            Assert.AreEqual("한글",submitted);
        } finally {
            if(second!=null && second.added) InputSystem.RemoveDevice(second);
            if(keyboard.added) InputSystem.RemoveDevice(keyboard);
            if(!game.enabled) game.enabled=true;
        }
    }
    [UnityTest] public IEnumerator TextFieldKeepsSupplementaryCharactersWhole() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");var t=game.GetType();
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        string submitted=null;
        var editing=t.GetField("editing",priv);
        var textKey=t.GetMethod("TextKey",priv);
        t.GetMethod("Edit",priv).Invoke(game,new object[]{"Name","한",3,(System.Action<string>)(s=>submitted=s)});
        var keyboard=InputSystem.AddDevice<Keyboard>();
        try {
            const string wave="\U0001F30A";
            // Exercise the same char callback as Input System, splitting the pair over two game frames.
            textKey.Invoke(game,new object[]{wave[0]});yield return null;yield return null;
            Assert.AreEqual("한",editing.GetValue(game));
            textKey.Invoke(game,new object[]{wave[1]});yield return null;yield return null;
            Assert.AreEqual("한"+wave,editing.GetValue(game));
            InputSystem.QueueStateEvent(keyboard,new KeyboardState(Key.Backspace));yield return null;yield return null;
            Assert.AreEqual("한",editing.GetValue(game),"Delete one full supplementary character");
            InputSystem.QueueStateEvent(keyboard,new KeyboardState());yield return null;yield return null;
            InputSystem.QueueTextEvent(keyboard,'글');yield return null;yield return null;
            textKey.Invoke(game,new object[]{wave[0]});textKey.Invoke(game,new object[]{wave[1]});
            yield return null;yield return null;
            Assert.AreEqual("한글",editing.GetValue(game),"Only one UTF-16 unit remains; reject the whole pair");
            InputSystem.QueueStateEvent(keyboard,new KeyboardState(Key.Enter));yield return null;yield return null;
            Assert.AreEqual("한글",submitted);
        } finally {InputSystem.RemoveDevice(keyboard);}
    }
    [UnityTest] public IEnumerator KeyboardGridPreservesColumnAtDone() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var t=game.GetType();var go=t.GetMethod("Go",priv);var nick=t.GetField("nick",priv);
        var oldNick=nick.GetValue(game);
        int Focus()=>(int)t.GetField("focus",priv).GetValue(game);
        string Where()=>t.GetProperty("Shown",priv).GetValue(game).ToString();
        const GamepadButton A=GamepadButton.South,D=GamepadButton.DpadDown,U=GamepadButton.DpadUp,
            L=GamepadButton.DpadLeft,R=GamepadButton.DpadRight;
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            // Edit the live name field, but never press the registration page's Save/Enter button.
            nick.SetValue(game,"");
            go.Invoke(game,new[]{System.Enum.Parse(go.GetParameters()[0].ParameterType,"Name")});
            yield return null;yield return null;
            yield return Tap(A);Assert.AreEqual("Input",Where());
            yield return Tap(R);yield return Tap(A); // B
            for(int i=0;i<3;i++) yield return Tap(D);
            Assert.AreEqual(31,Focus());
            yield return Tap(D);Assert.AreEqual(40,Focus(),"Done spans the full row");
            yield return Tap(R);Assert.AreEqual(40,Focus(),"Done has no horizontal neighbor");
            yield return Tap(U);Assert.AreEqual(31,Focus(),"Return to the same column");
            yield return Tap(L);yield return Tap(L);Assert.AreEqual(39,Focus(),"Wrap within the bottom row");
            yield return Tap(D);yield return Tap(D);Assert.AreEqual(9,Focus(),"Wrap through Done to the same top column");
            yield return Tap(U);Assert.AreEqual(40,Focus());yield return Tap(A);
            Assert.AreEqual("Name",Where());Assert.AreEqual("B",nick.GetValue(game));
        } finally {nick.SetValue(game,oldNick);InputSystem.RemoveDevice(pad);}
    }
    [UnityTest] public IEnumerator ScoreActionsFollowTheirVisibleRow() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");var t=game.GetType();
        const BindingFlags priv=BindingFlags.Instance|BindingFlags.NonPublic;
        var phase=t.GetField("phase");
        string Where()=>t.GetProperty("Shown",priv).GetValue(game).ToString();
        int Focus()=>(int)t.GetField("focus",priv).GetValue(game);
        void Score()=>phase.SetValue(game,System.Enum.Parse(phase.FieldType,"Score"));
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            t.GetField("soloTest").SetValue(game,true);
            t.GetMethod("LocalGame").Invoke(game,null);
            t.GetField("recorded",priv).SetValue(game,true); // Don't record this synthetic result.
            Score();yield return null;yield return null;
            yield return Tap(GamepadButton.DpadRight);Assert.AreEqual(1,Focus(),"Right selects Leave");
            yield return Tap(GamepadButton.DpadLeft);Assert.AreEqual(0,Focus());
            yield return Tap(GamepadButton.DpadDown);Assert.AreEqual(1,Focus(),"Vertical navigation still works");
            yield return Tap(GamepadButton.South);Assert.AreEqual("Main",Where());

            t.GetMethod("Embark",priv).Invoke(game,null);
            Score();yield return null;yield return null; // Unsuccessful expedition: Retry | Return to chart.
            yield return Tap(GamepadButton.DpadRight);Assert.AreEqual(1,Focus(),"Right must not leave Retry selected");
            yield return Tap(GamepadButton.South);
            float deadline=Time.realtimeSinceStartup+5;
            while(Where()!="Chart" && Time.realtimeSinceStartup<deadline) yield return null;
            Assert.AreEqual("Chart",Where());
        } finally {InputSystem.RemoveDevice(pad);}
    }
    [UnityTest] public IEnumerator EditingJoinCodeReturnsToItsRow() {
        yield return SceneManager.LoadSceneAsync("Harbor");yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");var t=game.GetType();
        const BindingFlags priv=BindingFlags.NonPublic|BindingFlags.Instance;
        var go=t.GetMethod("Go",priv);var code=t.GetField("join",priv);var focus=t.GetField("focus",priv);
        string Where()=>t.GetProperty("Shown",priv).GetValue(game).ToString();
        pad=InputSystem.AddDevice<Gamepad>();
        try {
            // Only use the local form; never select Join room or start a connection.
            go.Invoke(game,new[]{System.Enum.Parse(go.GetParameters()[0].ParameterType,"Join")});
            code.SetValue(game,"K");yield return null;yield return null;
            yield return Tap(GamepadButton.DpadDown);yield return Tap(GamepadButton.South);
            Assert.AreEqual("Input",Where());
            yield return Tap(GamepadButton.South); // append A
            yield return Tap(GamepadButton.Start);
            Assert.AreEqual("Join",Where());Assert.AreEqual("KA",code.GetValue(game));
            Assert.AreEqual(1,focus.GetValue(game),"Done must not focus the LAN toggle");
            yield return Tap(GamepadButton.South);
            Assert.AreEqual("Input",Where(),"A should reopen the code, not clear it by toggling LAN");
            yield return Tap(GamepadButton.South);yield return Tap(GamepadButton.East);
            Assert.AreEqual("Join",Where());Assert.AreEqual(1,focus.GetValue(game));
            Assert.AreEqual("KA",code.GetValue(game),"Back discards only the unsubmitted edit");
            Assert.AreEqual(false,t.GetField("localRoom",priv).GetValue(game));
        } finally {InputSystem.RemoveDevice(pad);}
    }
    [UnityTest] public IEnumerator GamepadWalkthrough() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        pad=InputSystem.AddDevice<Gamepad>();
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        string Where()=>game.GetType().GetProperty("Shown",BindingFlags.NonPublic|BindingFlags.Instance).GetValue(game).ToString();
        const GamepadButton A=GamepadButton.South,B=GamepadButton.East,D=GamepadButton.DpadDown;
        try {
            Assert.AreEqual("Title",Where());
            yield return Tap(A);
            Assert.AreEqual("Name",Where());
            yield return Tap(A);
            Assert.AreEqual("Input",Where());
            yield return Tap(A);
            yield return Tap(GamepadButton.Start);
            Assert.AreEqual("Name",Where());
            yield return Tap(D);yield return Tap(A);
            Assert.AreEqual("Hub",Where());
            yield return Tap(GamepadButton.DpadRight);
            yield return Tap(A);
            Assert.AreEqual("Chart",Where());
            yield return Tap(B);yield return Tap(GamepadButton.DpadLeft);
            yield return Tap(A);Assert.AreEqual("Main",Where());
            for(int i=0;i<7;i++) yield return Tap(D);
            yield return Tap(A);Assert.AreEqual("Settings",Where());
            yield return Tap(GamepadButton.DpadRight);
            yield return Tap(B);
            Assert.AreEqual("Main",Where());
            for(int i=0;i<3;i++) yield return Tap(D);
            yield return Tap(A);
            yield return new WaitForSecondsRealtime(.5f);
            Assert.AreEqual("Play",Where());
            yield return Tap(GamepadButton.Start);
            Assert.AreEqual("Pause",Where());
            yield return Tap(D);yield return Tap(A);Assert.AreEqual("Kit",Where());
            yield return Tap(B);
            Assert.AreEqual("Pause",Where());
            yield return Tap(B);
            Assert.AreEqual("Play",Where());
            yield return Tap(B);
            for(int i=0;i<3;i++) yield return Tap(D);
            yield return Tap(A);
            Assert.AreEqual("Main",Where());
        } finally {InputSystem.RemoveDevice(pad);}
    }
}
