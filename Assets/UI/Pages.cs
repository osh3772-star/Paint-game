using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.InputSystem;
using Unity.Services.Multiplayer;
using static UnityEngine.TextAnchor;

public enum Page {None,Title,Main,Connect,Room,Sync,Play,Name,Kit,Style,Setup,Join,Browse,Settings,Pause,Input,Message,Members,Solo,Hub,Chart,Workshop,Credits,Journal,Brief,HowTo}
public partial class Drift {
    Page page,overlay,previous,settingsFrom,writingPage;
    Page Shown=>overlay==Page.None?page:overlay;
    bool InMatch=>page==Page.Play;
    bool Playing=>InMatch && phase!=Phase.Score && overlay==Page.None;
    Preferences prefs;
    string nick="Pilot",join="",roomName="Drift Club",pwd="",problem="";
    int focus,optionsLast,dir,tab,filter,entryFrame;
    bool accept,clicked,hidden=true,upper=true;
    int mapIndex,minutes=3,accent;
    bool localRoom;
    float angle;
    Vector2 pointer,lastPointer;
    string typed="",editing="",prompt="";
    string targetId;
    int maxLength;
    Action<string> commit;
    Action action;
    IList<ISessionInfo> rooms;
    // The sheets' palette: charcoal containers, off-white text, neutral grey captions.
    static readonly Color Paper=new Color32(242,242,240,255),Soft=new Color32(176,176,186,255),
        Slate=new Color32(54,54,60,255),Glass=new Color32(20,20,24,242),Charcoal=new Color32(30,30,34,255);
    static readonly int[,] Pairs={{0xff6129,0x245aff},{0xf61d82,0x00c886},{0xffd91a,0x8835ee},{0xe69f00,0x0072b2},{0x06ddd9,0xe63353}};
    Color Tint(int side) {
        int c=Pairs[accent,side-1];
        return new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,255);
    }
    string L(string ko,string en)=>prefs!=null && prefs.english?en:ko;
    string MapName(int idx)=>idx switch {
        0=>L("해빛 부두","Sun Pier"),1=>L("자정 온실","Midnight Atrium"),
        2=>L("물결 전차역","Tide Station"),_=>L("등불 정비창","Lantern Works")};
    static int Wrap(int i,int n)=>(i%n+n)%n;
    static int Change(int i,int d,int max)=>Mathf.Clamp(i+d,1,max);
    bool testing=>lab || PeerCheck.Active || RunCheck.Arg("-jdRound")!=null || Application.isBatchMode;
    Task signIn;
    void Boot() {
        prefs=testing?new Preferences():Preferences.Load();
        OpenJournal();
        prefs.kit=Mathf.Clamp(prefs.kit,0,cfg.kits.Length-1);
        if(!string.IsNullOrWhiteSpace(prefs.nick)) nick=prefs.nick;
        accent=prefs.palette;
        field.Colors(Tint(1),Tint(2));
        if(testing) {
            prefs.quality=RunCheck.Arg("-jdQuality","0")=="1"?1:0;
            prefs.scale=Mathf.Clamp(int.Parse(RunCheck.Arg("-jdScale","2")),0,2);
            if(!Application.isEditor || lab) prefs.Video(cam,false);
        }
        prefs.Apply(controls,audioBank,cam,!testing);
        if(!testing) signIn=Link.Login();
    }
    void Save(bool screen=false) {
        prefs.Apply(controls,audioBank,cam,screen && !testing);
        if(!testing) prefs.Store();
    }
    void Go(Page to) {
        Keyboard.current?.SetIMEEnabled(to==Page.Input);
        capture=-1;
        if(fitting!=null) fitting.root.gameObject.SetActive(false);
        if(InMatch && to!=Page.Main && to!=Page.Room && to!=Page.Play) overlay=to;
        else {page=to;overlay=Page.None;}
        focus=0;optionsLast=0;entryFrame=Time.frameCount;
        typed="";action=null;
        audioBank.Play(Cue.Button,null,.85f,backing?.82f:1.2f);
    }
    public void LocalGame() {page=Page.Play;overlay=Page.None;StartRound();}
    async void OpenRoom(bool host,string id=null) {
        if(pwd.Length>0 && (pwd.Length<8 || pwd.Length>64)) {Alert(L("비밀번호는 8~64자입니다.","Password must be 8–64 characters."));return;}
        Go(Page.Connect);
        var l=new Link{nick=nick,kit=prefs.kit,look=prefs.look,room=roomName,map=mapIndex,minutes=minutes,accent=accent,rule=(int)rule,withBots=fillSeats};
        await l.Open(host,join,localRoom,pwd,hidden,id);
        pwd="";
        if(!this) {await l.Close();return;}
        if(l.error!=null) {Alert(Link.Describe(l.reason,prefs.english));return;}
        Probe(l);Go(Page.Room);
    }
    async void Leave(string reason=null) {
        if(AtSea) {ReturnToSea();return;}
        ResetTransfers();TidyMarkers();DropPodium();practice=soloTest=false;overlay=Page.None;page=Page.Connect;debugPanel=false;Time.timeScale=1;
        foreach(var p in crew) p.root.gameObject.SetActive(false);
        field.onDab=null;
        if(link!=null) {var l=link;link=null;await l.Close();}
        if(!this) return;
        accent=prefs.palette;field.Colors(Tint(1),Tint(2));
        Go(Page.Main);
        if(reason!=null) Alert(reason);
    }
    void Alert(string msg) {problem=msg;Go(Page.Message);}
    async void Browse() {
        Go(Page.Connect);
        try {
            await Link.Login();
            rooms=(await MultiplayerService.Instance.QuerySessionsAsync(new QuerySessionsOptions{Count=20})).Sessions;
            Go(Page.Browse);
        } catch(Exception) {Alert(L("목록을 불러오지 못했습니다.","Room list unavailable."));}
    }
    void OnEnable() {if(Keyboard.current!=null) Keyboard.current.onTextInput+=TextKey;}
    void OnDisable() {if(Keyboard.current!=null) Keyboard.current.onTextInput-=TextKey;}
    void TextKey(char c) {if(Shown==Page.Input && !char.IsControl(c) && typed.Length<64) typed+=c;}
    void Edit(string title,string value,int limit,Action<string> apply) {
        writingPage=Shown;prompt=title;editing=value;commit=apply;maxLength=limit;Go(Page.Input);
    }
    void KeyboardPanel() {
        const string letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_ ";
        var k=Keyboard.current;var pad=Gamepad.current;
        bool back=k?.backspaceKey.wasPressedThisFrame==true || pad?.buttonWest.wasPressedThisFrame==true;
        if(back && editing.Length>0) editing=editing[..^1];
        if(pad?.leftShoulder.wasPressedThisFrame==true) upper=!upper;
        if(k?.ctrlKey.isPressed==true && k.vKey.wasPressedThisFrame) {
            string paste=GUIUtility.systemCopyBuffer;
            if(paste!=null) foreach(char c in paste) if(!char.IsControl(c) && typed.Length<maxLength) typed+=c;
        }
        editing+=typed;typed="";
        if(editing.Length>maxLength) editing=editing[..maxLength];
        Scrim();
        Sheet(240,72,800,576,Glass);
        if(!Tape(216,46,62,prompt,30,Lime,500)) ui.Label(260,98,760,51,prompt,30,Lime);
        Sheet(310,162,660,61,Slate,"field");
        // A blinking caret and a length counter, like a real text field.
        bool blink=Mathf.Repeat(Now,1)<.55f;
        string shown=prompt==L("비밀번호","Password")?new string('•',editing.Length):editing;
        ui.Label(320,162,640,61,shown+(blink?"_":" "),26,Paper);
        if(ui.Has("box")) ui.Label(330,162,620,61,editing.Length+" / "+maxLength,15,Soft,MiddleRight);
        focus=Wrap(focus+dir,41);
        for(int i=0;i<40;i++) {
            string token=(upper?letters:letters.ToLowerInvariant())[i].ToString();
            if(Tile(i,310+(i%10)*66,246+(i/10)*58,60,49,token==" "? "␣":token,20) && k?.enterKey.wasPressedThisFrame!=true)
                action=()=>{if(editing.Length<maxLength) editing+=token;};
        }
        if(Tile(40,310,498,660,54,L("완료","Done"),23,false,false,true) || pad?.startButton.wasPressedThisFrame==true || k?.enterKey.wasPressedThisFrame==true)
            action=()=>{Go(writingPage);commit(editing.Trim());};
        if(!PadHints(442,566,32,17,Soft,new[]{"prompt_x","prompt_l","prompt_plus"},new[]{L("지우기","Delete"),L("대소문자","Case"),L("완료","Done")}))
            if(pad==null && ui.Has("box")) {
                // Keyboard: the keys that actually work here, on keycaps.
                string[] caps={"Backspace","Ctrl + V","Enter"};
                string[] words={L("지우기","Delete"),L("붙여넣기","Paste"),L("완료","Done")};
                float hw=HintsWidth(caps,words,32);
                Hints(640-hw/2,566,32,caps,words);
            } else ui.Label(270,564,740,36,L("X 지우기    LB 대소문자    START 완료","X Delete     LB Case     START Done"),17,Soft);
    }
    // off only changes the look (a dashed grey pill); the tile still fires as before.
    // primary marks the one forward action of a screen: it stays lime even when not focused.
    bool Tile(int id,float x,float y,float w,float h,string text,int size,bool left=false,bool off=false,bool primary=false) {
        bool over=pointer.x>=x && pointer.x<x+w && pointer.y>=y && pointer.y<y+h;
        if(over && (clicked || (pointer-lastPointer).sqrMagnitude>1)) focus=id;
        bool hot=focus==id;
        bool dim=off && ui.Has("button_off");
        // Lime fill means focus and nothing else. The screen's forward action (the CTA) carries its confirm key
        // inside; at rest it is a dark pill ringed in lime with lime lettering.
        // A disabled tile never lights up: focus shows as a pale rim around the dashed grey pill.
        bool lit=hot && !dim,cta=primary && !dim && ui.Has("button_focus") && ui.Has("row"),ring=cta && !hot;
        if(hot && dim && ui.Has("row")) ui.Art("row",x-5,y-5,w+10,h+10,Soft);
        if(ring) ui.Art("row",x-4,y-4,w+8,h+8,Lime);
        string key=lit?"button_focus":dim?"button_off":ui.Has("row")?"row":"button";
        Color? tint=key=="row"?new Color32(68,68,76,255):(Color?)null;
        // Small square tiles (the on-screen keyboard) are keycaps, not pills.
        bool cap=w<=64 && ui.Has("box");
        var pill=cap?ui.Box(x,y,w,h,hot?Lime:new Color32(68,68,76,255)):ui.Art(key,x,y,w,h,tint);
        bool art=pill;
        if(!art) ui.Box(x,y,w,h,hot?Lime:Slate);
        float inset=art?(left?Mathf.Max(24,h*.6f):Mathf.Max(16,h*.45f)):14;
        string icon=tileIcon;tileIcon=null;
        UnityEngine.UI.Graphic glyph=null;
        if(icon!=null && art && left && ui.Has(icon)) {
            float ih=h*.86f;
            glyph=ui.Art(icon,x+inset-6,y+(h-ih)/2-1,ih,ih);
            inset+=ih+4;
        }
        var caption=art?ui.Title(x+inset,y-1,w-2*inset,h,text,size,lit?Navy:dim?Soft:ring?Lime:Paper,left?MiddleLeft:MiddleCenter,0):
            ui.Label(x+inset,y,w-2*inset,h,text,size,hot?Navy:Paper,left?MiddleLeft:MiddleCenter);
        if(cta && art && !cap) CtaKey(x+w-inset,y,h);
        if(hot && art) {float k=Wobble(Now-focusAt);Scale(new Vector3(1+.045f*k,1-.08f*k,1),pill,caption,glyph);}
        bool fire=over&&clicked || hot && accept;
        if(fire && !cap && !dim) pressed=over && clicked?pointer:new Vector2(left?x+inset*.5f:x+w/2,y+h/2);
        return fire;
    }
    // The confirm key drawn inside a CTA's right end: the pad's A button, or an ENTER keycap.
    void CtaKey(float right,float y,float h) {
        float kh=Mathf.Min(26,h*.5f);
        if(Gamepad.current!=null && ui.Has("prompt_a")) {float kw=ui.Wide("prompt_a",kh);ui.Art("prompt_a",right-kw,y+(h-kh)/2,kw,kh);return;}
        float cw=ui.Measure("ENTER",11,true)+16;
        ui.Box(right-cw,y+(h-kh)/2,cw,kh,new Color32(20,20,24,255));
        ui.Title(right-cw,y+(h-kh)/2-1,cw,kh,"ENTER",11,Lime,MiddleCenter,0);
    }
    float rowX,rowY,rowW,rowStep,rowShown,rowGap,gapLast;
    // A small tape label that opens a group of rows; the rows after it move down to make room.
    void Group(string label,Color tint) {
        if(!ui.Has("tape_dark") || scroll>0) return;
        // Sections after the first get breathing room above their tag.
        float lead=rowIndex>0?8:0;
        rowGap+=lead;
        float y=rowY+(rowIndex-scroll)*rowStep+rowGap;
        rowGap+=31;
        // A solid lime tag with dark lettering, so each section break shows against the dark panel.
        float w=ui.Measure(label,16,true)+52;
        bool lime=ui.Has("tape_lime");
        ui.Art(lime?"tape_lime":"tape_dark",rowX-10+4,y-4+5,w,30,Shade);
        ui.Art(lime?"tape_lime":"tape_dark",rowX-10,y-4,w,30);
        ui.Title(rowX-10,y-4,w,30,label,16,lime?Ink:tint,MiddleCenter,lime?0:1.4f,TapeTilt(w,30));
    }
    int rowIndex,scroll;
    // fit sizes the panel to last frame's row count; pages with content below the rows pass false.
    void Panel(string heading,float x=66,float y=54,float width=520,float step=52,int visible=9,bool fit=true) {
        bool art=ui.Has("box");
        if(art) x-=36*(1-OutCubic(PageAge/.24f));
        // A dark fade under the menu column separates it from the bright scene.
        if(art && x<300) ui.Art("fade_h",ui.Left-40,ui.Top-40,x+width+340-ui.Left,ui.Bottom-ui.Top+80,new Color(0,0,0,.66f));
        gapLast=rowGap;rowGap=0;
        float tall=art && fit && optionsLast>0?Mathf.Clamp(96+Mathf.Min(optionsLast,visible)*step+20+gapLast,220,610):610;
        Sheet(x,y,width,tall,Glass);
        // A darker header band with a rule under it: the slot the heading tape sits in, so the tape belongs to the panel.
        if(art) {
            ui.Rect(x+6,y+6,width-12,50,new Color32(19,19,23,255));
            ui.Rect(x+6,y+56,width-12,3,new Color32(54,54,62,255));
        }
        // The heading tape straddles the panel's top edge and hangs past its left side.
        bool taped=Tape(x-22,y-24,64,heading,30,Lime,width-4);
        if(!taped) {
            ui.Box(x+28,y+26,58,6,Lime);
            ui.Label(x+28,y+38,width-56,58,heading,33,Paper,MiddleLeft);
        }
        rowIndex=0;rowX=x+25;rowY=y+(taped?78:111);rowW=width-50;rowStep=step;
        scroll=Mathf.Max(0,focus-visible+1);
        if(scroll>0) ui.Label(x+width-85,y+38,55,58,"↑",23,Lime);
    }
    // rowIcon, set just before a Row call, puts that icon at the row's left; it applies to that one row only.
    string rowIcon,tileIcon;
    void Row(string caption,Action run,string value=null,Action<int> cycle=null,bool primary=false) {
        string icon=rowIcon;rowIcon=null;
        int id=rowIndex++;
        optionsLast=rowIndex;
        float y=rowY+(id-scroll)*rowStep+rowGap;
        rowShown=-1;
        if(id<scroll || y-rowGap+rowStep>rowY+472) return;
        rowShown=y;
        tileIcon=icon;
        bool fire=Tile(id,rowX,y,rowW,rowStep-6,caption,20,true,false,primary);
        float edge=ui.Has("button")?(rowStep-6)*.45f:20;
        if(value!=null) ui.Label(rowX+16,y,rowW-16-edge,rowStep-6,value,18,focus==id?Navy:new Color32(200,200,212,255),MiddleRight);
        if(focus==id && cycle!=null && dir!=0) action=()=>cycle(dir);
        if(fire) action=run;
    }
    // A stepper with arrows around the value when the art is mapped.
    // left and right show two colour chips before the stepper, for the team palette rows.
    void Choice(string caption,string value,Action<int> change,Color? left=null,Color? right=null) {
        if(!ui.Has("stepper")) {Row(caption,()=>change(1),"‹  "+value+"  ›",change);return;}
        int id=rowIndex;
        Row(caption,()=>{change(1);Step(id,1);},null,d=>{change(d);Step(id,d);});
        if(rowShown<0) return;
        float h=rowStep-14,cap=h*1.05f,w=Mathf.Clamp(Mathf.Max(ui.Measure(value,17)+2*cap+12,rowW*.4f),h*4.2f,rowW*.6f);
        float x=rowX+rowW-w-(rowStep-6)*.3f,y=rowShown+4;
        float slide=stepId==id?stepDir*16*(1-OutCubic((Now-stepAt)/.2f)):0;
        ui.Art("stepper",x,y,w,h);
        if(clicked && pointer.x>=x && pointer.x<x+cap && pointer.y>=y && pointer.y<y+h)
            action=()=>{change(-1);Step(id,-1);};
        var shown=ui.Label(x+cap+slide,y,w-2*cap,h,value,17,Paper);
        if(stepId==id) shown.color=new Color(1,1,1,Mathf.Lerp(.2f,1,OutCubic((Now-stepAt)/.2f)))*Paper;
        if(left.HasValue && ui.Has("swatch")) {
            float cw=ui.Wide("swatch",h);
            ui.Art("swatch",x-2*cw-10,y,cw,h,left);
            ui.Art("swatch",x-cw-4,y,cw,h,right??left);
        }
    }
    void Check(string caption,bool value,Action change) {
        string key=value?"toggle_on":"toggle_off";
        if(!ui.Has(key)) {Row(caption,change,value?"ON":"OFF",_=>change());return;}
        int id=rowIndex;
        Row(caption,()=>{change();Flip(id);},null,_=>{change();Flip(id);});
        if(rowShown<0) return;
        float h=rowStep-16,w=ui.Wide(key,h);
        var knob=ui.Art(key,rowX+rowW-w-(rowStep-6)*.3f,rowShown+5,w,h);
        if(flipId==id && Now-flipAt<.3f) {float s=OutBack((Now-flipAt)/.24f);Scale(new Vector3(Mathf.LerpUnclamped(.6f,1,s),Mathf.LerpUnclamped(1.18f,1,s),1),knob);}
    }
    bool backing;
    void Back() {backing=true;StepBack();backing=false;}
    void StepBack() {
        switch(Shown) {
            case Page.Title:return;
            case Page.Connect:case Page.Sync:return;
            case Page.Hub:Go(Page.Title);return;
            case Page.Main:case Page.Credits:case Page.Journal:Go(Page.Hub);return;
            case Page.Chart:Go(Page.Hub);focus=1;return;
            case Page.Workshop:case Page.Brief:Go(Page.Chart);return;
            case Page.HowTo:Go(guideBefore);return;
            case Page.Input:Go(writingPage);return;
            case Page.Room:Leave();return;
            case Page.Play:if(phase!=Phase.Score) Go(Page.Pause);else Leave();return;
            case Page.Pause:Go(Page.None);return;
            case Page.Settings:Save(true);Go(settingsFrom);return;
            case Page.Kit:case Page.Style:
                if(practice && Shown==Page.Kit) me?.ApplyWeaponStyle(prefs.look);
                UpdateSeat();Go(previous);return;
            case Page.Name:Go(Page.Title);return;
            case Page.Solo:accent=prefs.palette;field.Colors(Tint(1),Tint(2));Go(Page.Main);return;
            default:Go(Online?Page.Room:Page.Main);return;
        }
    }
    float heldAt;
    int heldDir;
    int Repeat(int value) {
        if(value==0) {heldDir=0;return 0;}
        if(heldDir==value && Time.unscaledTime<heldAt) return 0;
        heldAt=Time.unscaledTime+(heldDir==value?.105f:.33f);heldDir=value;return value;
    }
    void Menus() {
        if(link?.error!=null) {
            if(link.retryable) Recover();else Leave(Link.Describe(link.reason,prefs.english));
            return;
        }
        var k=Keyboard.current;var pad=Gamepad.current;var m=Mouse.current;
        if(curtain.Busy) return;
        if(Curtain.Back && capture>=0) {capture=-1;return;}
        if(Curtain.Back && Shown!=Page.Title || pad?.startButton.wasPressedThisFrame==true && Shown is Page.Play or Page.Pause) {Back();return;}
        float scale=Mathf.Min(Screen.width/1280f,Screen.height/720f);
        lastPointer=pointer;
        var raw=m?.position.ReadValue()??Vector2.zero;
        pointer=new Vector2((raw.x-Screen.width*.5f)/scale+640,360-(raw.y-Screen.height*.5f)/scale);
        clicked=m?.leftButton.wasPressedThisFrame==true;
        accept=k?.enterKey.wasPressedThisFrame==true || pad?.buttonSouth.wasPressedThisFrame==true;
        var stick=pad?.leftStick.ReadValue()??Vector2.zero;
        var axis=pad?.dpad.ReadValue()??Vector2.zero;
        int step=k?.upArrowKey.isPressed==true || axis.y>.5f || stick.y>.65f?-1:k?.downArrowKey.isPressed==true || axis.y<-.5f || stick.y<-.65f?1:0;
        int horizontal=k?.leftArrowKey.isPressed==true || axis.x<-.5f || stick.x<-.65f?-1:k?.rightArrowKey.isPressed==true || axis.x>.5f || stick.x>.65f?1:0;
        int change=Repeat(step!=0?step:horizontal*2);
        dir=change/2;
        if(Shown==Page.Hub && change!=0) {
            if(dir!=0) focus=focus<2?1-focus:2+Wrap(focus-2+dir,6);
            else focus=focus<2?(focus==0?2:5):(focus<5?0:1);
        } else if(Math.Abs(change)==1 && optionsLast>0) focus=Wrap(focus+change*(Shown==Page.Input?10:1),optionsLast);
        if(Shown==Page.Input) optionsLast=41;
        else if(m!=null && optionsLast>1 && Mathf.Abs(m.scroll.ReadValue().y)>.1f)
            focus=Mathf.Clamp(focus-(int)Mathf.Sign(m.scroll.ReadValue().y),0,optionsLast-1);
        if(change!=0) audioBank.Play(Cue.Button,null,.38f,Math.Abs(change)==2?dir>0?1.24f:1.12f:change>0?1:1.06f);
        action=null;pressed=null;
        ui.fade=ui.Has("panel")?Mathf.Clamp01(PageAge/.16f):1;
        DrawPage();
        ui.fade=1;
        if(action!=null) {
            var call=action;action=null;
            if(pressed is {} spot) {Splash(spot.x,spot.y,Lime);audioBank.Play(Cue.Plop,null,.22f,1.5f);}
            else audioBank.Play(Cue.Button,null,.55f,1.1f);
            call();
        }
        DrawBursts();
    }
}
